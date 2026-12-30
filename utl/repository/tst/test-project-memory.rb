require 'fileutils'
require 'minitest/autorun'
require 'open3'
require 'tmpdir'
require_relative '../verify-project-memory'

class ProjectMemoryTest < Minitest::Test
  SOURCE = 'src/res/corpus/cognition/capability/example/a.md'
  ROLE = '.ai4x/agent/example/ROLE.md'
  LOCAL = '.ai4x/agent/example/cap/a.md'

  def write(path, content)
    FileUtils.mkdir_p(File.dirname(path))
    File.write(path, content)
  end

  def git(*args)
    out, err, status = Open3.capture3('git', *args)
    raise err unless status.success?
    out.strip
  end

  def commit(message)
    git('add', '.')
    git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', message)
    git('rev-parse', 'HEAD')
  end

  MANIFEST = '.ai4x/agent/example/cap.compose.json'

  def select_capability(pin)
    write(MANIFEST, JSON.generate('capabilities' => { 'a' => { 'source' => SOURCE, 'version' => '0.1.0' }.merge(pin) }))
  end

  def pins(source)
    { 'contract_blob' => git('hash-object', source),
      'metadata_blob' => git('hash-object', source.sub('.md', '.meta.json')) }
  end

  def fixture
    scratch = File.expand_path('../../../.ai4x/local/verification', __dir__)
    FileUtils.mkdir_p(scratch)
    Dir.mktmpdir('project-memory.', scratch) do |dir|
      Dir.chdir(dir) do
        git('init', '-q', '-b', 'trunk')
        write(SOURCE, "# A\n")
        write(SOURCE.sub('.md', '.meta.json'), JSON.generate(id: 'a', version: '0.1.0', requires: [], conflicts: []))
        rev = commit('Corpus source pair')
        write('.ai4x/.gitignore', "/local/\n/generated/\n")
        write('AGENTS.md', "[role](#{ROLE}#role)\n")
        write('.github/copilot-instructions.md', "[role](../#{ROLE}#role)\n")
        write(LOCAL, File.read(SOURCE))
        write(LOCAL.sub('.md', '.meta.json'), File.read(SOURCE.sub('.md', '.meta.json')))
        write(ROLE, "# Role\n\n[Capabilities](cap.compose.json)\n")
        select_capability('revision' => rev)
        commit('Project adoption')
        yield
      end
    end
  end

  def audit
    result = ProjectMemory.new
    result.check
    result
  end

  def test_old_source_path_remains_bound_to_its_revision
    fixture do
      old = 'src/resources/corpus/capability/example/a.md'
      FileUtils.mkdir_p(File.dirname(old))
      git('mv', SOURCE, old)
      git('mv', SOURCE.sub('.md', '.meta.json'), old.sub('.md', '.meta.json'))
      revision = commit('Record old source')
      git('mv', old, SOURCE)
      git('mv', old.sub('.md', '.meta.json'), SOURCE.sub('.md', '.meta.json'))
      commit('Move inventory')
      select_capability('source' => old, 'revision' => revision)
      result = audit
      assert_empty result.errors
      assert_empty result.unverified
      select_capability('revision' => revision)
      assert_match(/source pair differs/, audit.errors.join)
    end
  end

  def test_valid_and_broken_links
    fixture do
      assert_empty audit.errors
      write('AGENTS.md', "[invalid section](#{ROLE}#absent)\n[untracked](untracked.md)\n")
      write('untracked.md', '# Exists only here')
      write(SOURCE, "[selection](cap.compose.yaml)\n")
      assert_match(/unresolved tracked link cap.compose.yaml/, audit.errors.join)
      assert_match(/missing anchor/, audit.errors.join)
      assert_match(/unresolved tracked link untracked.md/, audit.errors.join)
    end
  end

  def test_metadata_and_private_boundaries
    fixture do
      path = LOCAL.sub('.md', '.meta.json')
      original = JSON.parse(File.read(path))
      write(path, JSON.generate(original.reject { |k, _| k == 'id' }))
      assert_match(/expected id a/, audit.errors.join)
      write(path, JSON.generate(original.reject { |k, _| k == 'version' }))
      assert_match(/expected version string/, audit.errors.join)
      write(path, JSON.generate(original.merge('conflicts' => 'invalid')))
      assert_match(/invalid conflicts/, audit.errors.join)
      write(path, JSON.generate(original.merge('requires' => %w[missing])))
      assert_match(/missing role prerequisite missing/, audit.errors.join)
      write(path, JSON.generate(original.merge('conflicts' => %w[a])))
      assert_match(/selected conflicting capability a/, audit.errors.join)
      write(path, JSON.generate(original.merge('version' => '0.2.0')))
      assert_match(/version mismatch/, audit.errors.join)
      write(path, '{"id":"a","id":"a"}')
      assert_match(/duplicate JSON key/, audit.errors.join)
      File.unlink(path)
      assert_match(/missing paired metadata/, audit.errors.join)
      write('.ai4x/local/secret', 'ignored')
      git('add', '-f', '.ai4x/local/secret')
      assert_match(/local\/ contains tracked material/, audit.errors.join)
      write('.ai4x/.gitignore', "/local/\n")
      assert_match(/generated\/ must be ignored/, audit.errors.join)
    end
  end

  def test_roles_link_to_each_selection_and_preserve_json_bytes
    fixture do
      write(ROLE, "# Role\n")
      assert_match(/missing capability selection link/, audit.errors.join)
      git('restore', ROLE)
      metadata = LOCAL.sub('.md', '.meta.json')
      write(metadata, File.read(metadata) + "\n")
      assert_match(/source pair differs/, audit.errors.join)
      git('restore', metadata)
      File.unlink(MANIFEST)
      assert_match(/missing tracked selection/, audit.errors.join)
    end
  end

  def test_pin_and_shallow_history
    fixture do
      origin = Dir.pwd
      checkout = File.join(origin, 'shallow')
      git('clone', '--quiet', '--depth', '1', "file://#{origin}", checkout)
      Dir.chdir(checkout) do
        result = audit
        assert_empty result.errors
        assert_match(/outside available trunk history/, result.unverified.join)
      end
      write(LOCAL, "# altered\n")
      assert_match(/source pair differs/, audit.errors.join)
    end
  end

  def test_blob_adoption_survives_upstream_change
    fixture do
      select_capability(pins(SOURCE))
      assert_empty audit.errors
      commit('Adopt blob pair')
      write(SOURCE, "# New upstream version\n")
      commit('Evolve upstream')
      assert_empty audit.errors
      wrong_source = SOURCE.sub('/example/', '/unrelated/')
      write(wrong_source, "# Unrelated content\n")
      write(wrong_source.sub('.md', '.meta.json'), File.read(SOURCE.sub('.md', '.meta.json')))
      commit('Different source at a second path')
      declaration = File.read(MANIFEST)
      write(MANIFEST, declaration.sub(SOURCE, wrong_source))
      assert_match(/pinned pair unavailable at historical source/, audit.errors.join)
      write(MANIFEST, declaration)
      write(LOCAL, 'corrupt')
      assert_match(/pinned blobs differ/, audit.errors.join)
    end
  end

  def test_retained_evidence_needs_the_project_pair_at_its_declared_revision
    fixture do
      revision = git('rev-parse', 'HEAD')
      earlier = git('rev-parse', 'HEAD^')
      write(SOURCE, "# Later corpus contract\n")
      select_capability(pins(LOCAL).merge('retained_revision' => revision))
      text = File.read(MANIFEST)
      assert_empty audit.errors
      write(MANIFEST, text.sub(pins(LOCAL).fetch('metadata_blob'), '0' * 40))
      assert_match(/source pair differs/, audit.errors.join)
      write(MANIFEST, text.sub(revision, earlier))
      assert_match(/source pair differs/, audit.errors.join)
      write(MANIFEST, text)
      File.unlink(SOURCE)
      assert_match(/missing mapped Corpus pair/, audit.errors.join)
    end
  end

  def declare_graph(edges)
    rows = {}
    edges.each do |id, requires|
      src = SOURCE.sub('/a.md', "/#{id}.md")
      cap = LOCAL.sub('/a.md', "/#{id}.md")
      [src, cap].each do |path|
        write(path, "# #{id}\n")
        write(path.sub('.md', '.meta.json'), JSON.generate(id: id, version: '0.1.0', requires: requires, conflicts: []))
      end
      rows[id] = { 'version' => '0.1.0', 'source' => src }
    end
    rev = commit('Update Corpus graph')
    rows.each_value { |row| row['revision'] = rev }
    write(MANIFEST, JSON.generate('capabilities' => rows))
  end

  def test_historical_json_requires_the_exact_pin_and_omits_only_owner
    fixture do
      local = LOCAL.sub('.md', '.meta.json')
      current = JSON.parse(File.read(local))
      historical = JSON.pretty_generate({ 'owner' => 'former' }.merge(current))
      write(SOURCE.sub('.md', '.meta.json'), historical)
      write(local, historical)
      revision = commit('Historical source and retained adoption')
      pin = pins(SOURCE)
      copy = JSON.pretty_generate(current)
      write(local, copy)
      write(SOURCE.sub('.md', '.meta.json'), copy)
      [{ 'revision' => revision }, pin, pin.merge('retained_revision' => revision)].each do |selection|
        select_capability(selection)
        assert_empty audit.errors
        assert_empty audit.unverified
      end
      write(local, historical)
      refute_empty audit.errors
      write(local, copy + "\n")
      assert_match(/source pair differs/, audit.errors.join)
      write(local, copy)
      select_capability(pin.merge('retained_revision' => revision, 'metadata_blob' => git('hash-object', local)))
      assert_match(/source pair differs/, audit.errors.join)
    end
  end

  def test_legacy_blob_and_commit_pins_survive_metadata_conversion
    fixture do
      old = SOURCE.sub('.md', '.meta.yaml')
      write(old, "id: a\nversion: 0.1.0\nowner: former\nrequires: []\nconflicts: []\n")
      File.unlink(SOURCE.sub('.md', '.meta.json'))
      revision = commit('Historical source with YAML metadata')
      select_capability('revision' => revision)
      assert_empty audit.errors
      blob_pin = { 'contract_blob' => git('hash-object', SOURCE), 'metadata_blob' => git('hash-object', old) }
      select_capability(blob_pin)
      assert_empty audit.errors
      local = LOCAL.sub('.md', '.meta.json')
      write(local, JSON.generate(JSON.parse(File.read(local)).merge('changed' => true)))
      assert_match(/pinned blobs differ/, audit.errors.join)
    end
  end

  def test_selection_rejects_unknown_pins_duplicate_ids_and_unsafe_paths
    fixture do
      original = File.read(MANIFEST)
      write(MANIFEST, original.sub('"a":', '"a":{},"a":'))
      assert_match(/duplicate JSON key/, audit.errors.join)
      write(MANIFEST, original.sub(SOURCE, 'src/res/corpus/cognition/capability/../a.md'))
      assert_match(/invalid capability provenance/, audit.errors.join)
      select_capability('revision' => 'HEAD')
      assert_match(/invalid capability provenance/, audit.errors.join)
      select_capability(pins(SOURCE).merge('revision' => git('rev-parse', 'HEAD')))
      assert_match(/invalid capability provenance/, audit.errors.join)
    end
  end

  def test_diamond_and_prerequisite_cycles
    fixture do
      graph = { 'a' => %w[b c], 'b' => %w[d], 'c' => %w[d], 'd' => [] }
      declare_graph(graph)
      assert_empty audit.errors
      declare_graph(graph.merge('d' => %w[d]))
      assert_match(/prerequisite cycle among d/, audit.errors.join)
      declare_graph(graph.merge('d' => %w[b]))
      assert_match(/prerequisite cycle among b, d/, audit.errors.join)
    end
  end

  def test_topic_only_provenance_and_absent_trunk
    fixture do
      original = File.read(MANIFEST)
      git('switch', '-qc', 'intermediate')
      write(SOURCE, "# Topic-only contract\n")
      write(LOCAL, File.read(SOURCE))
      topic_commit = commit('Intermediate source')
      write(MANIFEST, original.gsub(/[0-9a-f]{40}/, topic_commit))
      assert_match(/outside available trunk history/, audit.errors.join)
      select_capability(pins(SOURCE))
      assert_empty audit.errors
      write(SOURCE, "# Actual final source\n")
      assert_match(/pinned pair unavailable/, audit.errors.join)
      git('branch', '-D', 'trunk')
      result = audit
      assert_empty result.errors
      assert_match(/integration trunk history unavailable/, result.unverified.join)
    end
  end
end
