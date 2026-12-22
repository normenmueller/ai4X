#!/usr/bin/env ruby
# Inspect the tracked project instance and its offline evidence from the repository root.
require 'digest'
require 'open3'
require 'pathname'
require 'set'
require 'tsort'
require 'uri'
require_relative 'pinned-data'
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
    @links = Hash.new { |hash, path| hash[path] = Set.new }
    @legacy = {}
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
        @links[path] << target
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
    files.grep(/\.meta\.json\z/).each do |path|
      id = File.basename(path, '.meta.json')
      errors << "#{path}: missing paired contract" unless contracts.include?(id)
      next unless readable?(path)
      begin
        data = PinnedData.mapping(File.binread(path))
        raise "expected id #{id}" unless data['id'] == id
        raise 'expected version string' unless data['version'].is_a?(String) && !data['version'].empty?
        %w[requires conflicts].each do |rel|
          refs = data.fetch(rel, [])
          unless refs.is_a?(Array) && refs.uniq == refs && refs.all? { |v| v.is_a?(String) && v.match?(/\A[a-z0-9]+(?:-[a-z0-9]+)*\z/) }
            raise "invalid #{rel}"
          end
          refs.each do |ref|
            if rel == 'requires' && !contracts.include?(ref)
              errors << "#{path}: missing role prerequisite #{ref}"
            elsif rel == 'conflicts' && contracts.include?(ref)
              errors << "#{path}: selected conflicting capability #{ref}"
            end
          end
        end
        metadata[id] = data
      rescue PinnedData::Invalid, RuntimeError => e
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
    manifest = File.join(File.dirname(role), 'cap.compose.json')
    errors << "#{role}: missing capability selection link" unless @links[role].include?(manifest)
    return errors << "#{role}: missing tracked selection #{manifest}" unless readable?(manifest)
    selection = PinnedData.mapping(File.binread(manifest))
    pins = selection['capabilities']
    unless selection.keys == ['capabilities'] && pins.is_a?(Hash) && !pins.empty?
      return errors << "#{manifest}: expected capabilities keyed by ID"
    end
    pins.each do |id, pin|
      label = "#{manifest}:#{id}"
      unless valid_pin?(id, pin)
        errors << "#{label}: invalid capability provenance"
        next
      end
      errors << "#{label}: version mismatch for #{id}" unless metadata.dig(id, 'version') == pin['version']
      local = cap_dir + id + '.md'
      unless pair(local).all? { |path| readable?(path) }
        errors << "#{label}: missing local pair"
        next
      end
      source = pin['source']
      if pin.key?('revision')
        verify_commit_pair(label, local, source, pin['revision'])
      elsif pin.key?('retained_revision')
        errors << "#{label}: missing mapped Corpus pair #{source}" unless pair(source).all? { |path| readable?(path) }
        verify_commit_pair(label, local, local, pin['retained_revision'], pin.values_at('contract_blob', 'metadata_blob'))
      else
        verify_blob_pair(label, local, source, pin.values_at('contract_blob', 'metadata_blob'))
      end
    end
    contracts.each do |id|
      errors << "#{cap_dir}#{id}.md: missing paired metadata" unless metadata.key?(id)
      errors << "#{role}: missing provenance for #{id}" unless pins.key?(id)
    end
  rescue PinnedData::Invalid => e
    errors << "#{role}: #{e.message}"
  end

  def valid_pin?(id, pin)
    return false unless id.match?(/\A[a-z0-9]+(?:-[a-z0-9]+)*\z/) && pin.is_a?(Hash)
    source = pin['source']
    return false unless source.is_a?(String) && source.match?(
      %r{\Asrc/(?:res/corpus/cognition/capability|resources/corpus/capabilit(?:y|ies))/(?:[a-zA-Z0-9_-]+/)*#{id}\.md\z}
    )
    return false unless pin['version'].is_a?(String) && !pin['version'].empty?
    keys = (pin.keys - %w[source version]).sort
    [%w[revision], %w[contract_blob metadata_blob], %w[contract_blob metadata_blob retained_revision]].include?(keys) &&
      keys.all? { |k| pin[k].is_a?(String) && pin[k].match?(/\A[0-9a-f]{40}\z/) }
  end

  def historical_gap(message)
    (@shallow ? unverified : errors) << message
  end

  def pair(path)
    [path, path.sub(/\.md\z/, '.meta.json')]
  end

  def blob_id(path)
    @blobs[path] ||= begin
      bytes = File.binread(path)
      Digest::SHA1.hexdigest("blob #{bytes.bytesize}\0".b + bytes)
    end
  end

  def pair_at?(revision, source, local, pin = nil)
    # A legacy source must have the original metadata object at the exact
    # path. Only that object may be decoded and compared across formats.
    out, status = git('rev-parse', '--verify', "#{revision}:#{source}")
    return false unless status.success? && out.strip == blob_id(local)
    return false if pin && pin.first != out.strip
    path = pair(source).last
    meta, status = git('rev-parse', '--verify', "#{revision}:#{path}")
    if status.success?
      return false if pin && pin.last != meta.strip
      return meta.strip == blob_id(pair(local).last)
    end
    meta, status = git('rev-parse', '--verify', "#{revision}:#{path.sub(/json$/, 'yaml')}")
    return false unless status.success? && (!pin || pin.last == meta.strip)
    data = @legacy[meta.strip] ||= begin
      bytes, found = git('cat-file', 'blob', meta.strip)
      return false unless found.success?
      PinnedData.mapping(PinnedData.legacy_json(bytes))
    end
    data.eql?(PinnedData.mapping(File.binread(pair(local).last)))
  end

  def verify_commit_pair(label, local, source, revision, pin = nil)
    return unverified << "#{label}: integration trunk history unavailable" unless @trunk
    unless @commits.fetch(revision) { @commits[revision] = git('merge-base', '--is-ancestor', revision, @trunk).last.success? }
      historical_gap("#{label}: source commit outside available trunk history: #{revision}")
      return
    end
    unless pair_at?(revision, source, local, pin)
      errors << "#{label}: source pair differs at #{revision}:#{source}"
    end
  end

  def verify_blob_pair(label, local, source, ids)
    unless ids.first == blob_id(local)
      errors << "#{label}: pinned blobs differ from the local capability pair"
      return
    end
    return if pair(local).map { |p| blob_id(p) } == ids &&
              pair(source).all? { |p| readable?(p) } && pair(source).map { |p| blob_id(p) } == ids
    return unverified << "#{label}: integration trunk history unavailable" unless @trunk
    commits, status = git('rev-list', @trunk, '--', *pair(source), source.sub(/\.md\z/, '.meta.yaml'))
    return if status.success? && commits.lines.any? { |rev| pair_at?(rev.strip, source, local, ids) }
    historical_gap("#{label}: pinned pair unavailable at historical source #{source} or pinned blobs differ")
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
