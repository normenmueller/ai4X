require 'fileutils'
require 'minitest/autorun'
require 'open3'
require 'tmpdir'
require_relative '../verify-corpus-compositions'

class CorpusCompositionsTest < Minitest::Test
  INV = CorpusCompositions::INVENTORY
  CAP = 'src/resources/corpus/agent/example/agent/cap'
  MANIFEST = "#{CAP}/cap.compose.yaml"

  def git(*args)
    out, err, status = Open3.capture3('git', *args)
    raise err unless status.success?
    out.strip
  end

  def write(path, text)
    FileUtils.mkdir_p(File.dirname(path))
    File.write(path, text)
  end

  def commit(label)
    git('add', '.')
    git('commit', '-qm', label)
    git('rev-parse', 'HEAD')
  end

  def manifest(pin)
    write(MANIFEST, "version: 0.1.0\nsources:\n  - kind: import\n    key: ai4x-corpus\n    inv: #{INV}\n    #{pin}\n    caps: [a]\n")
  end

  def materialize
    Dir.glob("#{INV}/*/*").each { |p| FileUtils.cp(p, CAP) }
  end

  def fixture
    scratch = File.expand_path('../../../.ai4x/local/verification', __dir__)
    FileUtils.mkdir_p(scratch)
    Dir.mktmpdir('compositions.', scratch) do |dir|
      repo = File.join(dir, 'source')
      FileUtils.mkdir(repo)
      Dir.chdir(repo) do
        git('init', '-q', '-b', 'trunk')
        git('config', 'user.name', 'Fixture')
        git('config', 'user.email', 'fixture@example.invalid')
        { 'a' => %w[b], 'b' => %w[c], 'c' => [] }.each do |id, deps|
          write("#{INV}/group/#{id}.md", "# #{id}\n")
          write("#{INV}/group/#{id}.meta.yaml", "id: #{id}\nversion: 0.1.0\nrequires: [#{deps.join(', ')}]\n")
        end
        rev = commit('Publish source inventory')
        write(File.join(File.dirname(CAP), 'ROLE.md'), '# Fixture')
        manifest("ref: #{rev}")
        materialize
        commit('Adopt the original selection')
        yield dir, repo
      end
    end
  end

  def audit
    result = CorpusCompositions.new
    result.run
    result
  end

  def test_squash_and_subsequent_upstream_change_in_a_fresh_clone
    fixture do |dir, repo|
      git('switch', '-qc', 'change')
      write("#{INV}/group/c.md", "Corrected prerequisite\n")
      materialize
      git('add', INV)
      tree = git('write-tree', "--prefix=#{INV}/")
      manifest("inventory_tree: #{tree}")
      assert_empty audit.errors
      topic = commit('Prepare corrected source and adoption together')
      git('switch', '-q', 'trunk')
      git('merge', '-q', '--squash', 'change')
      commit('Integrate corrected inventory and role')
      git('branch', '-D', 'change')
      write("#{INV}/group/c.md", "Later upstream evolution\n")
      commit('Evolve only the source inventory')

      clone = File.join(dir, 'fresh')
      git('clone', '-q', '--single-branch', "file://#{repo}", clone)
      Dir.chdir(clone) do
        _, _, old_topic_found = Open3.capture3('git', 'cat-file', '-e', topic)
        refute old_topic_found.success?
        result = audit
        assert_empty result.errors
        assert_empty result.unverified
      end
    end
  end

  def test_ref_source_and_exact_transitive_copies
    fixture do
      assert_empty audit.errors
      write("#{INV}/group/c.md", "Later upstream content\n")
      assert_empty audit.errors
      write("#{CAP}/c.md", "Corrupt copied bytes\n")
      assert_match(/differs from pinned inventory/, audit.errors.join)
      git('restore', "#{CAP}/c.md")
      File.unlink("#{CAP}/c.meta.yaml")
      assert_match(/missing tracked file/, audit.errors.join)
      git('restore', "#{CAP}/c.meta.yaml")
      write("#{CAP}/old.md", "stale\n")
      git('add', "#{CAP}/old.md")
      assert_match(/unselected local copy/, audit.errors.join)
    end
  end

  def test_invalid_pin_type_source_and_shallow_proof
    fixture do |dir, repo|
      rev = git('rev-parse', 'HEAD')
      manifest("inventory_tree: #{rev}")
      assert_match(/must identify a tree/, audit.errors.join)
      wrong = git('rev-parse', "HEAD:#{CAP}")
      manifest("inventory_tree: #{wrong}")
      assert_match(/not established at/, audit.errors.join)
      manifest("ref: #{rev}\n    inventory_tree: #{wrong}")
      assert_match(/exactly one/, audit.errors.join)
      git('restore', MANIFEST)
      shallow = File.join(dir, 'shallow')
      git('clone', '--quiet', '--depth', '1', "file://#{repo}", shallow)
      Dir.chdir(shallow) do
        result = audit
        assert_empty result.errors
        assert_match(/missing Git object|outside available checkout history/, result.unverified.join)
      end
    end
  end
end
