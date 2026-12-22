#!/usr/bin/env ruby
# Validate the reusable profiles against the inventory identified by each import.
require 'digest'
require 'open3'
require 'set'
require_relative 'pinned-data'
require_relative 'integration-history'

class CorpusCompositions
  INVENTORY = 'src/res/corpus/cognition/capability'
  HISTORICAL_INVENTORY = 'src/resources/corpus/capability'
  PROFILES = %r{\Asrc/res/corpus/cognition/agent/[^/]+/[^/]+/}
  class Invalid < StandardError; end
  class Unavailable < StandardError; end

  attr_reader :errors, :unverified

  def initialize
    @files = git('ls-files', '-z').split("\0").to_set
    @shallow = git('rev-parse', '--is-shallow-repository').strip == 'true'
    @trunk = IntegrationHistory.trunk
    @trees = {}
    @inventories = {}
    @history = {}
    @hashes = {}
    @legacy = {}
    @errors = []
    @unverified = []
  end

  def git(*args)
    out, err, ok = Open3.capture3('git', *args)
    raise Invalid, err.strip unless ok.success?
    out
  end

  def run
    roles = @files.grep(PROFILES).grep(%r{/ROLE\.md\z})
    raise Invalid, 'no tracked Corpus profiles' if roles.empty?
    manifests = @files.grep(PROFILES).grep(%r{/cap/cap\.compose\.json\z})
    expected = roles.map { |role| role.sub(/ROLE\.md\z/, 'cap/cap.compose.json') }
    (manifests - expected).each { |file| errors << "#{file}: no matching profile" }
    expected.each do |manifest|
      begin
        verify_profile(manifest)
      rescue Unavailable => e
        unverified << "#{manifest}: #{e.message}"
      rescue Invalid, PinnedData::Invalid, SystemCallError => e
        errors << "#{manifest}: #{e.message}"
      end
    end
  end

  def contents(path)
    raise Invalid, "missing tracked file #{path}" unless @files.include?(path) && File.file?(path)
    raise Invalid, "symlink at #{path}" unless File.realpath(path) == File.expand_path(path)
    File.binread(path)
  end

  def blob_id(path)
    @hashes[path] ||= begin
      bytes = contents(path)
      Digest::SHA1.hexdigest("blob #{bytes.bytesize}\0".b + bytes)
    end
  end

  def check_copy(path, oid, local)
    bytes = contents(local)
    matches = if path.end_with?('.meta.yaml')
                @legacy[oid] ||= PinnedData.mapping(PinnedData.legacy_json(git('cat-file', 'blob', oid)))
                @legacy[oid].eql?(PinnedData.mapping(bytes))
              else
                blob_id(local) == oid
              end
    raise Invalid, "#{local} differs from pinned inventory" unless matches
  end

  def unavailable(detail)
    raise(@shallow ? Unavailable : Invalid, detail)
  end

  def tree_entries(tree)
    @trees[tree] ||= git('ls-tree', '-rz', tree).split("\0").to_h do |entry|
      header, path = entry.split("\t", 2)
      mode, type, hash = header.split
      raise Invalid, "unexpected inventory entry #{path}" unless type == 'blob' && %w[100644 100755].include?(mode)
      [path, [mode, hash]]
    end
  end

  def working_inventory?(tree)
    entries = tree_entries(tree)
    paths = @files.select { |p| p.start_with?(INVENTORY + '/') }
    return false unless paths.length == entries.size
    paths.all? do |path|
      relative = path.delete_prefix(INVENTORY + '/')
      entry = entries[relative]
      entry && File.file?(path) && entry == [File.stat(path).mode.anybits?(0o111) ? '100755' : '100644', blob_id(path)]
    end
  end

  def inventory(source)
    raise Invalid, 'expected ai4x-corpus inventory import' unless source.is_a?(Hash) &&
      source['kind'] == 'import' && source['key'] == 'ai4x-corpus' &&
      [INVENTORY, HISTORICAL_INVENTORY].include?(source['inv'])
    fields = source.keys & %w[ref inventory_tree]
    raise Invalid, 'expected exactly one of ref and inventory_tree' unless fields.one?
    field = fields.first
    raise Invalid, 'unexpected inventory import fields' unless source.keys.sort == (%w[caps inv key kind] << field).sort
    pin = source[field]
    raise Invalid, "invalid #{field} object ID" unless pin.is_a?(String) && pin.match?(/\A[0-9a-f]{40}\z/)
    path = source['inv']
    @inventories[[path, field, pin]] ||= begin
      type, _, exists = Open3.capture3('git', 'cat-file', '-t', pin)
      unavailable("missing Git object #{pin}") unless exists.success?
      if field == 'ref'
        raise Invalid, 'ref must identify a commit' unless type.strip == 'commit'
        raise Unavailable, 'integration trunk history unavailable' unless @trunk
        _, _, ancestor = Open3.capture3('git', 'merge-base', '--is-ancestor', pin, @trunk)
        unavailable("source commit outside available trunk history: #{pin}") unless ancestor.success?
        tree = git('rev-parse', '--verify', "#{pin}:#{path}").strip
      else
        raise Invalid, 'inventory_tree must identify a tree' unless type.strip == 'tree'
        tree = pin
        unless path == INVENTORY && working_inventory?(tree)
          # Only accept a historical tree that actually occupied the declared inventory path.
          raise Unavailable, 'integration trunk history unavailable' unless @trunk
          @history[path] ||= git('rev-list', @trunk, '--', path).lines.map(&:strip)
          found = @history[path].any? do |oid|
            out, _, ok = Open3.capture3('git', 'rev-parse', '--verify', "#{oid}:#{path}")
            ok.success? && out.strip == tree
          end
          unavailable("tree #{tree} not established at #{path}") unless found
        end
      end
      entries = tree_entries(tree)
      by_id = entries.keys.grep(/\.meta\.(?:yaml|json)\z/).group_by do |p|
        File.basename(p).sub(/\.meta\.(?:yaml|json)\z/, '')
      end
      [entries, by_id]
    end
  end

  def ids(value, field)
    unless value.is_a?(Array) && value.all? { |id| id.is_a?(String) && id.match?(/\A[a-z0-9]+(?:-[a-z0-9]+)*\z/) } && value.uniq == value
      raise Invalid, "invalid capability IDs in #{field}"
    end
    value
  end

  def verify_profile(manifest)
    document = PinnedData.mapping(contents(manifest))
    unless document.keys.sort == %w[sources version] && document['version'].is_a?(String) && !document['version'].empty?
      raise Invalid, 'expected version and sources in composition'
    end
    sources = document['sources']
    raise Invalid, 'expected at least one inventory source' unless sources.is_a?(Array) && !sources.empty?
    directory = File.dirname(manifest) + '/'
    expected = Set.new
    conflicts = {}
    sources.each do |source|
      entries, by_id = inventory(source)
      selected = ids(source['caps'], 'caps')
      raise Invalid, 'empty capability selection' if selected.empty?
      visited = Set.new
      walk = lambda do |id, pending|
        raise Invalid, "prerequisite cycle at #{id}" if pending.include?(id)
        next if visited.include?(id)
        candidates = by_id.fetch(id, [])
        raise Invalid, "missing or ambiguous inventory capability #{id}" unless candidates.one?
        meta = candidates.first
        [meta.sub(/\.meta\.(?:yaml|json)\z/, '.md'), meta].each do |path|
          local = directory + File.basename(path).sub(/\.meta\.yaml\z/, '.meta.json')
          raise Invalid, "#{path} missing from pinned inventory" unless entries[path]
          check_copy(path, entries[path].last, local)
          expected << local
        end
        metadata = PinnedData.mapping(contents(directory + id + '.meta.json'))
        raise Invalid, "#{meta} declares a different id" unless metadata['id'] == id
        conflicts[id] = ids(metadata.fetch('conflicts', []), 'conflicts')
        ids(metadata.fetch('requires', []), 'requires').each { |dep| walk.call(dep, pending + [id]) }
        visited << id
      end
      selected.each { |id| walk.call(id, []) }
    end
    conflicts.each do |id, excluded|
      incompatible = excluded & conflicts.keys
      raise Invalid, "#{id} conflicts with selected #{incompatible.join(', ')}" unless incompatible.empty?
    end
    copies = @files.select { |p| p.start_with?(directory) && (p.end_with?('.md') || p.end_with?('.meta.json', '.meta.yaml')) }
    extra = copies.to_set - expected
    raise Invalid, "unselected local copy #{extra.first}" unless extra.empty?
  end
end

if __FILE__ == $PROGRAM_NAME
  root, ok = Open3.capture2('git', 'rev-parse', '--show-toplevel')
  abort 'Run in an ai4X checkout' unless ok.success?
  Dir.chdir(root.chomp)
  begin
    audit = CorpusCompositions.new
    audit.run
    audit.errors.each { |error| warn "[ai4x] ERROR corpus-composition: #{error}" }
    audit.unverified.each { |error| warn "[ai4x] UNVERIFIED corpus-composition: #{error}" }
    exit 1 unless audit.errors.empty?
    exit 2 unless audit.unverified.empty?
    puts '[ai4x] corpus-composition: inventory pins, selected pairs and prerequisites passed'
  rescue CorpusCompositions::Invalid => e
    abort "[ai4x] ERROR corpus-composition: #{e.message}"
  end
end
