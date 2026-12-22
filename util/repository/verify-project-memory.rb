#!/usr/bin/env ruby
# Inspect the tracked project instance and its offline evidence from the repository root.
require 'date'
require 'digest'
require 'open3'
require 'pathname'
require 'set'
require 'tsort'
require 'uri'
require 'yaml'
require_relative 'integration-history'

class ProjectMemory
  attr_reader :errors, :unverified

  def initialize
    listing, status = git('ls-files', '-z')
    raise 'Git index unavailable' unless status.success?
    @tracked = listing.split("\0").to_set
    @errors = []
    @unverified = []
    @shallow = git('rev-parse', '--is-shallow-repository').first.strip == 'true'
    @trunk = IntegrationHistory.trunk
    @commits = {}
    @blobs = {}
    @anchors = {}
  end

  def git(*args)
    out, _, status = Open3.capture3('git', *args)
    [out, status]
  end

  def check
    %w[.ai4x/local/ .ai4x/generated/].each do |prefix|
      errors << "#{prefix} contains tracked material" if @tracked.any? { |p| p.start_with?(prefix) }
      errors << "#{prefix} must be ignored" unless git('check-ignore', '--no-index', '-q', '--', prefix + 'probe').last.success?
    end
    memory = @tracked.grep(%r{\A\.ai4x/}).reject { |p| p.match?(%r{\A\.ai4x/(local|generated)/}) }
    (memory.grep(/\.md\z/) + %w[AGENTS.md .github/copilot-instructions.md]).each { |p| check_links(p) }
    roles = memory.grep(%r{\A\.ai4x/agent/[^/]+/ROLE\.md\z})
    roles.each { |p| check_role(p, memory) if readable?(p) }
  end

  def readable?(path)
    @tracked.include?(path) && File.file?(path) && File.realpath(path) == File.expand_path(path)
  end

  def prose(path)
    fence = nil
    File.foreach(path).with_index(1) do |line, n|
      marker = line[/^ {0,3}(`{3,}|~{3,})/, 1]
      if fence
        fence = nil if marker && marker.start_with?(fence) && line.strip == marker
      elsif marker
        fence = marker
      else
        yield line, n
      end
    end
  end

  def anchors(path)
    @anchors[path] ||= begin
      result = Set.new
      prose(path) do |line, _|
        title = line[/^ {0,3}\#{1,6}\s+(.+?)\s*\z/, 1]
        next unless title
        slug = title.sub(/\s+#+\z/, '').downcase.gsub(/[^\p{L}\p{M}\p{N} _-]/, '').tr(' ', '-')
        candidate = slug
        suffix = 0
        while result.include?(candidate)
          suffix += 1
          candidate = "#{slug}-#{suffix}"
        end
        result << candidate
      end
      result
    end
  end

  def check_links(path)
    unless readable?(path)
      errors << "#{path}: missing tracked Markdown file"
      return
    end
    prose(path) do |line, n|
      # The host facades and Project Memory use inline Markdown links.
      line.gsub(/(`+).*?\1/, '').scan(/\]\((?:<([^>]+)>|((?:[^\s()]|\([^()]*\))+))(?:\s+["'][^"']*["'])?\)/) do |angle, plain|
        href = angle || plain
        next if href.match?(%r{\A(?:[a-z][a-z0-9+.\-]*:|//)}i)
        target, fragment = href.split('#', 2).map { |part| URI::DEFAULT_PARSER.unescape(part) }
        target = target.empty? ? path : Pathname(File.dirname(path)).join(target).cleanpath.to_s
        if !readable?(target)
          errors << "#{path}:#{n}: unresolved tracked link #{href}"
        elsif fragment && !fragment.empty? && !anchors(target).include?(fragment)
          errors << "#{path}:#{n}: missing anchor #{href}"
        end
      end
    end
  end

  def check_role(role, memory)
    cap_dir = File.join(File.dirname(role), 'cap') + '/'
    files = memory.select { |p| p.start_with?(cap_dir) }
    metadata = {}
    contracts = files.grep(/\.md\z/).map { |p| File.basename(p, '.md') }.to_set
    files.grep(/\.meta\.yaml\z/).each do |path|
      id = File.basename(path, '.meta.yaml')
      errors << "#{path}: missing paired contract" unless contracts.include?(id)
      next unless readable?(path)
      begin
        raw = File.read(path)
        raise 'expected one YAML document' unless Psych.parse_stream(raw).children.one?
        data = YAML.safe_load(raw, permitted_classes: [Date])
        raise 'expected a metadata mapping' unless data.is_a?(Hash)
        keys = Psych.parse(raw).root.children.each_slice(2).map { |key, _| key.value }
        raise 'duplicate metadata key' unless keys.uniq == keys
        raise "expected id #{id}" unless data['id'] == id
        raise 'expected version string' unless data['version'].is_a?(String) && !data['version'].empty?
        %w[requires conflicts].each do |rel|
          refs = data.fetch(rel, [])
          raise "invalid #{rel}" unless refs.is_a?(Array) && refs.all? { |v| v.is_a?(String) }
          refs.each do |ref|
            if rel == 'requires' && !contracts.include?(ref)
              errors << "#{path}: missing role prerequisite #{ref}"
            elsif rel == 'conflicts' && contracts.include?(ref)
              errors << "#{path}: selected conflicting capability #{ref}"
            end
          end
        end
        metadata[id] = data
      rescue Psych::Exception, RuntimeError => e
        errors << "#{path}: #{e.message}"
      end
    end
    dependencies = lambda do |id, &block|
      metadata[id].fetch('requires', []).select { |other| metadata.key?(other) }.each(&block)
    end
    TSort.each_strongly_connected_component(metadata.method(:each_key), dependencies) do |group|
      if group.size > 1 || metadata[group.first].fetch('requires', []).include?(group.first)
        errors << "#{role}: prerequisite cycle among #{group.sort.join(', ')}"
      end
    end
    pins = {}
    revision = nil
    retained = false
    retained_commit = nil
    prose(role) do |line, n|
      if line.start_with?('#')
        revision = nil
        retained_commit = nil
        retained = line.strip == '## Retained capabilities'
      end
      retained_commit = Regexp.last_match(1) if line =~ /Retained from project revision `([a-f0-9]{40})`/
      revision = line[/`([0-9a-f]{40})`/, 1] if line.match?(/(?:revision|commit)\s+`/i)
      source = line[%r{`(src/(?:res/corpus/cognition/capability|resources/corpus/capabilit(?:y|ies))/[^`]+\.md)`}, 1]
      next unless source
      id = line[/\]\(cap\/([a-z0-9-]+)\.md\)/, 1]
      version = line[/\]\(cap\/[^)]+\)(?:\s*\|\s*|\s+)([\w.+-]+)/, 1]
      label = "#{role}:#{n}"
      if !id || !version || File.basename(source) != "#{id}.md" || Pathname(source).cleanpath.to_s != source
        errors << "#{label}: invalid capability provenance row"
        next
      end
      errors << "#{label}: duplicate provenance for #{id}" if pins.key?(id)
      pins[id] = true
      errors << "#{label}: version mismatch for #{id}" unless metadata.dig(id, 'version') == version
      local = cap_dir + id + '.md'
      next unless readable?(local) && readable?(local.sub(/\.md\z/, '.meta.yaml'))
      blobs = line.scan(/\|\s*`([0-9a-f]{40})`\s*(?=\|)/).flatten
      if retained
        if !retained_commit || blobs != pair(local).map { |p| blob_id(p) }
          errors << "#{label}: invalid retained project revision or blob pair"
        elsif !pair(source).all? { |p| readable?(p) }
          errors << "#{label}: missing mapped Corpus pair #{source}"
        else
          verify_commit_pair(label, local, local, retained_commit)
        end
      elsif !blobs.empty?
        verify_blob_pair(label, local, source, blobs)
      elsif revision
        verify_commit_pair(label, local, source, revision)
      else
        errors << "#{label}: missing source pin"
      end
    end
    contracts.each do |id|
      errors << "#{cap_dir}#{id}.md: missing paired metadata" unless metadata.key?(id)
      errors << "#{role}: missing provenance for #{id}" unless pins.key?(id)
    end
  end

  def historical_gap(message)
    (@shallow ? unverified : errors) << message
  end

  def pair(path)
    [path, path.sub(/\.md\z/, '.meta.yaml')]
  end

  def blob_id(path)
    @blobs[path] ||= begin
      bytes = File.binread(path)
      Digest::SHA1.hexdigest("blob #{bytes.bytesize}\0".b + bytes)
    end
  end

  def pair_at?(revision, source, ids)
    pair(source).zip(ids).all? do |path, id|
      out, status = git('rev-parse', '--verify', "#{revision}:#{path}")
      status.success? && out.strip == id
    end
  end

  def verify_commit_pair(label, local, source, revision)
    return unverified << "#{label}: integration trunk history unavailable" unless @trunk
    unless @commits.fetch(revision) { @commits[revision] = git('merge-base', '--is-ancestor', revision, @trunk).last.success? }
      historical_gap("#{label}: source commit outside available trunk history: #{revision}")
      return
    end
    ids = pair(local).map { |path| blob_id(path) }
    errors << "#{label}: source pair differs at #{revision}:#{source}" unless pair_at?(revision, source, ids)
  end

  def verify_blob_pair(label, local, source, ids)
    unless ids == pair(local).map { |path| blob_id(path) }
      errors << "#{label}: pinned blobs differ from the local capability pair"
      return
    end
    return if pair(source).all? { |p| readable?(p) } && pair(source).map { |p| blob_id(p) } == ids
    return unverified << "#{label}: integration trunk history unavailable" unless @trunk
    commits, status = git('rev-list', @trunk, '--', *pair(source))
    return if status.success? && commits.lines.any? { |rev| pair_at?(rev.strip, source, ids) }
    historical_gap("#{label}: pinned pair unavailable at historical source #{source}")
  end
end

if __FILE__ == $PROGRAM_NAME
  root, ok = Open3.capture2('git', 'rev-parse', '--show-toplevel')
  abort 'Run in an ai4X checkout' unless ok.success?
  Dir.chdir(root.chomp)
  audit = ProjectMemory.new
  audit.check
  audit.errors.uniq.each { |x| warn "[ai4x] ERROR project-memory: #{x}" }
  audit.unverified.uniq.each { |x| warn "[ai4x] UNVERIFIED project-memory: #{x}" }
  exit 1 unless audit.errors.empty?
  exit 2 unless audit.unverified.empty?
  puts '[ai4x] project-memory: links, selection, provenance and private paths passed'
end
