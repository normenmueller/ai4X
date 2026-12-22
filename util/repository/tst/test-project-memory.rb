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

  def fixture
    scratch = File.expand_path('../../../.ai4x/local/verification', __dir__)
    FileUtils.mkdir_p(scratch)
    Dir.mktmpdir('project-memory.', scratch) do |dir|
      Dir.chdir(dir) do
        git('init', '-q', '-b', 'trunk')
        write(SOURCE, "# A\n")
        write(SOURCE.sub('.md', '.meta.yaml'), "id: a\nversion: 0.1.0\nrequires: []\nconflicts: []\n")
        rev = commit('Corpus source pair')
        write('.ai4x/.gitignore', "/local/\n/generated/\n")
        write('AGENTS.md', "[role](#{ROLE}#role)\n")
        write('.github/copilot-instructions.md', "[role](../#{ROLE}#role)\n")
        write(LOCAL, File.read(SOURCE))
        write(LOCAL.sub('.md', '.meta.yaml'), File.read(SOURCE.sub('.md', '.meta.yaml')))
        write(ROLE, "# Role\n\nSource at revision `#{rev}`.\n\n| [a](cap/a.md) | 0.1.0 | `#{SOURCE}` |\n")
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
      git('mv', SOURCE.sub('.md', '.meta.yaml'), old.sub('.md', '.meta.yaml'))
      revision = commit('Record old source')
      git('mv', old, SOURCE)
      git('mv', old.sub('.md', '.meta.yaml'), SOURCE.sub('.md', '.meta.yaml'))
      commit('Move inventory')
      write(ROLE, "# Role\n\nSource at revision `#{revision}`.\n\n| [a](cap/a.md) | 0.1.0 | `#{old}` |\n")
      result = audit
      assert_empty result.errors
      assert_empty result.unverified
      write(ROLE, File.read(ROLE).sub(old, SOURCE))
      assert_match(/source pair differs/, audit.errors.join)
    end
  end

  def test_valid_and_broken_links
    fixture do
      assert_empty audit.errors
      write('AGENTS.md', "[invalid section](#{ROLE}#absent)\n[untracked](untracked.md)\n")
      write('untracked.md', '# Exists only here')
      assert_match(/missing anchor/, audit.errors.join)
      assert_match(/unresolved tracked link untracked.md/, audit.errors.join)
    end
  end

  def test_metadata_and_private_boundaries
    fixture do
      path = LOCAL.sub('.md', '.meta.yaml')
      original = File.read(path)
      write(path, original.sub(/^id: .*\n/, ''))
      assert_match(/expected id a/, audit.errors.join)
      write(path, original.sub(/^version: .*\n/, ''))
      assert_match(/expected version string/, audit.errors.join)
      write(path, original.sub('conflicts: []', 'conflicts: invalid'))
      assert_match(/invalid conflicts/, audit.errors.join)
      write(path, original)
      write(path, File.read(path).sub('requires: []', 'requires: [missing]'))
      assert_match(/missing role prerequisite missing/, audit.errors.join)
      write(path, File.read(path).sub('conflicts: []', 'conflicts: [a]'))
      assert_match(/selected conflicting capability a/, audit.errors.join)
      write(path, File.read(path).sub('version: 0.1.0', 'version: 0.2.0'))
      assert_match(/version mismatch/, audit.errors.join)
      write(path, File.read(path) + "id: a\n")
      assert_match(/duplicate metadata key/, audit.errors.join)
      File.unlink(path)
      assert_match(/missing paired metadata/, audit.errors.join)
      write('.ai4x/local/secret', 'ignored')
      git('add', '-f', '.ai4x/local/secret')
      assert_match(/local\/ contains tracked material/, audit.errors.join)
      write('.ai4x/.gitignore', "/local/\n")
      assert_match(/generated\/ must be ignored/, audit.errors.join)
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
      pins = [SOURCE, SOURCE.sub('.md', '.meta.yaml')].map { |path| git('hash-object', path) }
      write(ROLE, "# Role\n\n| [a](cap/a.md) | 0.1.0 | `#{SOURCE}` | `#{pins[0]}` | `#{pins[1]}` |\n")
      assert_empty audit.errors
      commit('Adopt blob pair')
      write(SOURCE, "# New upstream version\n")
      commit('Evolve upstream')
      assert_empty audit.errors
      wrong_source = SOURCE.sub('/example/', '/unrelated/')
      write(wrong_source, "# Unrelated content\n")
      write(wrong_source.sub('.md', '.meta.yaml'), File.read(SOURCE.sub('.md', '.meta.yaml')))
      commit('Different source at a second path')
      declaration = File.read(ROLE)
      write(ROLE, declaration.sub(SOURCE, wrong_source))
      assert_match(/pinned pair unavailable at historical source/, audit.errors.join)
      write(ROLE, declaration)
      write(LOCAL, 'corrupt')
      assert_match(/pinned blobs differ/, audit.errors.join)
    end
  end

  def test_retained_evidence_needs_the_project_pair_at_its_declared_revision
    fixture do
      revision = git('rev-parse', 'HEAD')
      earlier = git('rev-parse', 'HEAD^')
      pins = [LOCAL, LOCAL.sub('.md', '.meta.yaml')].map { |path| git('hash-object', path) }
      write(SOURCE, "# Later corpus contract\n")
      text = "# Role\n\n## Retained capabilities\n\nRetained from project revision `#{revision}`.\n\n| [a](cap/a.md) | 0.1.0 | `#{SOURCE}` | `#{pins[0]}` | `#{pins[1]}` |\n"
      write(ROLE, text)
      assert_empty audit.errors
      write(ROLE, text.sub(revision, earlier))
      assert_match(/source pair differs/, audit.errors.join)
      write(ROLE, text)
      File.unlink(SOURCE)
      assert_match(/missing mapped Corpus pair/, audit.errors.join)
    end
  end

  def declare_graph(edges)
    rows = []
    edges.each do |id, requires|
      src = SOURCE.sub('/a.md', "/#{id}.md")
      cap = LOCAL.sub('/a.md', "/#{id}.md")
      [src, cap].each do |path|
        write(path, "# #{id}\n")
        write(path.sub('.md', '.meta.yaml'), "id: #{id}\nversion: 0.1.0\nrequires: [#{requires.join(', ')}]\nconflicts: []\n")
      end
      rows << "| [#{id}](cap/#{id}.md) | 0.1.0 | `#{src}` |"
    end
    rev = commit('Update Corpus graph')
    write(ROLE, "# Role\nSource at revision `#{rev}`.\n" + rows.join("\n") + "\n")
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
      original = File.read(ROLE)
      git('switch', '-qc', 'intermediate')
      write(SOURCE, "# Topic-only contract\n")
      write(LOCAL, File.read(SOURCE))
      topic_commit = commit('Intermediate source')
      write(ROLE, original.gsub(/[0-9a-f]{40}/, topic_commit))
      assert_match(/outside available trunk history/, audit.errors.join)
      pins = [SOURCE, SOURCE.sub('.md', '.meta.yaml')].map { |path| git('hash-object', path) }
      declaration = "# Role\n| [a](cap/a.md) | 0.1.0 | `#{SOURCE}` | `#{pins[0]}` | `#{pins[1]}` |\n"
      write(ROLE, declaration)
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
