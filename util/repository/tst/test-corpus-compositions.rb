require 'fileutils'
require 'minitest/autorun'
require 'open3'
require 'tmpdir'
require_relative '../verify-corpus-compositions'

class CorpusCompositionsTest < Minitest::Test
  INV = 'src/res/corpus/cognition/capability'
  PREVIOUS = 'src/resources/corpus/capability'
  CAP = 'src/res/corpus/cognition/agent/example/agent/cap'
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

  def manifest(pin, path = INV)
    write(MANIFEST, "version: 0.1.0\nsources:\n  - kind: import\n    key: ai4x-corpus\n    inv: #{path}\n    #{pin}\n    caps: [a]\n")
  end

  def materialize(path = INV)
    Dir.glob("#{path}/*/*").each { |p| FileUtils.cp(p, CAP) }
  end

  def fixture(path = INV)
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
          write("#{path}/group/#{id}.md", "# #{id}\n")
          write("#{path}/group/#{id}.meta.yaml", "id: #{id}\nversion: 0.1.0\nrequires: [#{deps.join(', ')}]\n")
        end
        rev = commit('Publish source inventory')
        write(File.join(File.dirname(CAP), 'ROLE.md'), '# Fixture')
        manifest("ref: #{rev}", path)
        materialize(path)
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

  def test_curator_can_discover_the_inventory_and_profiles_in_the_checkout
    Dir.chdir(File.expand_path('../../..', __dir__)) do
      agents = 'src/res/corpus/cognition/agent'
      instructions = File.read("#{agents}/curation/mechthild/ROLE.md")
      assert_includes instructions, "`#{INV}/README.md`"
      assert File.file?("#{INV}/README.md")
      assert_includes instructions, "`#{agents}/<domain>/<name>/ROLE.md`"
      profiles = Dir.glob("#{agents}/*/*/ROLE.md")
      refute_empty profiles
      profiles.each do |role|
        assert File.file?(File.join(File.dirname(role), 'cap/cap.compose.yaml')), role
      end
    end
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

  def test_imports_require_the_inventory_path_at_the_pinned_revision
    fixture(PREVIOUS) do
      revision = git('rev-parse', 'HEAD')
      tree = git('rev-parse', "#{revision}:#{PREVIOUS}")
      FileUtils.mkdir_p(File.dirname(INV))
      git('mv', PREVIOUS, INV)
      write("#{INV}/group/c.md", "New inventory content\n")
      current = commit('Move and evolve the inventory')

      ["ref: #{revision}", "inventory_tree: #{tree}"].each do |pin|
        manifest(pin, PREVIOUS)
        result = audit
        assert_empty result.errors
        assert_empty result.unverified
        # A valid import must not satisfy a second import with the wrong path from cache.
        entry = File.read(MANIFEST).split("sources:\n").last
        File.open(MANIFEST, 'a') { |f| f.write(entry.sub(PREVIOUS, INV)) }
        refute_empty audit.errors
      end

      materialize
      current_tree = git('rev-parse', "#{current}:#{INV}")
      manifest("inventory_tree: #{current_tree}", PREVIOUS)
      assert_match(/not established at/, audit.errors.join)
      manifest("ref: #{current}", PREVIOUS)
      refute_empty audit.errors
      manifest("ref: #{current}", 'unrelated/path')
      assert_match(/expected ai4x-corpus inventory import/, audit.errors.join)
    end
  end

  def test_transitive_conflict_in_materialized_profile
    fixture do
      path = "#{INV}/group/a.meta.yaml"
      write(path, File.read(path) + "conflicts: [c]\n")
      materialize
      source = commit('Conflicting transitive selection')
      manifest("ref: #{source}")
      assert_match(/a conflicts with selected c/, audit.errors.join)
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
        assert_match(/missing Git object|outside available trunk history/, result.unverified.join)
      end
    end
  end

  def test_rejects_history_that_will_disappear_after_a_squash
    fixture do
      git('switch', '-qc', 'intermediate')
      write("#{INV}/group/c.md", "Topic-only source\n")
      materialize
      transient = commit('Temporary source revision on the topic')
      manifest("ref: #{transient}")
      assert_match(/outside available trunk history/, audit.errors.join)
      tree = git('rev-parse', "#{transient}:#{INV}")
      manifest("inventory_tree: #{tree}")
      assert_empty audit.errors
      write("#{INV}/group/c.md", "Actual final source\n")
      commit('Integration would omit the intermediate source tree')
      assert_match(/not established at/, audit.errors.join)
    end
  end

  def test_detached_ci_merge_and_remote_only_trunk
    fixture do |dir, _repo|
      base = git('rev-parse', 'trunk')
      git('switch', '-qc', 'topic')
      write('sample', "topic\n")
      commit('Topic contribution')
      git('switch', '-q', 'trunk')
      git('merge', '-q', '--no-ff', '-m', 'Synthetic merge', 'topic')
      tip = git('rev-parse', 'HEAD')
      git('switch', '-q', '--detach')
      git('branch', '-D', 'trunk')
      git('update-ref', 'refs/remotes/origin/trunk', base)
      assert_equal base, IntegrationHistory.trunk
      git('update-ref', '-d', 'refs/remotes/origin/trunk')

      event = File.join(dir, 'event.json')
      write(event, JSON.generate('pull_request' => {'base' => { 'ref' => 'trunk', 'sha' => base },
                                                    'head' => { 'sha' => git('rev-parse', 'topic') }}))
      env = { 'GITHUB_ACTIONS' => 'true', 'GITHUB_EVENT_NAME' => 'pull_request', 'GITHUB_REF' => 'refs/pull/42/merge',
              'GITHUB_SHA' => tip, 'GITHUB_EVENT_PATH' => event }
      previous = env.keys.to_h { |key| [key, ENV[key]] }
      begin
        ENV.update(env)
        assert_equal base, IntegrationHistory.trunk
        assert_empty audit.unverified
        ENV['GITHUB_SHA'] = '0' * 40
        assert_nil IntegrationHistory.trunk
        result = audit
        assert_empty result.errors
        assert_match(/integration trunk history unavailable/, result.unverified.join)
        ENV.update('GITHUB_EVENT_NAME' => 'push', 'GITHUB_REF' => 'refs/heads/trunk', 'GITHUB_SHA' => tip)
        assert_equal tip, IntegrationHistory.trunk
      ensure
        ENV.update(previous)
      end
    end
  end
end
