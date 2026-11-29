require "yaml"
require "tmpdir"
require "fileutils"
require "open3"
require "minitest/autorun"

class HaskellSelectionTest < Minitest::Test
  WORKFLOW = YAML.load_file(".github/workflows/verify.yml")
  SELECT = WORKFLOW.fetch("jobs").fetch("structure").fetch("steps").find { |step| step["id"] == "select" }.fetch("run")

  def assert_selection(required:, draft:, attempt:, expected:, deferred: false, source: "")
    scratch = ".ai4x/local/verification"
    FileUtils.mkdir_p(scratch)
    Dir.mktmpdir("haskell-selection-", scratch) do |dir|
      output = File.join(dir, "output")
      summary = File.join(dir, "summary")
      env = { "GITHUB_OUTPUT" => output, "GITHUB_STEP_SUMMARY" => summary,
              "REQUIRED" => required.to_s, "DRAFT" => draft.to_s,
              "GITHUB_RUN_ATTEMPT" => attempt.to_s, "SOURCE" => source }
      log, status = Open3.capture2e(env, "bash", "-euc", SELECT)
      assert status.success?, log
      values = File.readlines(output, chomp: true).to_h { |line| line.split("=", 2) }
      assert_equal expected.to_s, values.fetch("required")
      assert_equal deferred.to_s, values.fetch("deferred")
      assert_match(/\A[0-9a-f]{40}\z/, values.fetch("tree"))
      assert_includes File.read(summary), source unless source.empty?
    end
  end

  def test_draft_only_defers_first_attempt_on_a_technical_change
    assert_selection(required: true, draft: true, attempt: 1, expected: false, deferred: true)
    assert_selection(required: true, draft: true, attempt: 2, expected: true)
    assert_selection(required: false, draft: true, attempt: 1, expected: false)
  end

  def test_reviewable_pr_manual_run_and_integration_without_evidence_require_linux
    assert_selection(required: true, draft: false, attempt: 1, expected: true)
    assert_selection(required: false, draft: false, attempt: 1, expected: false)
  end

  def test_verified_integration_evidence_is_linked
    assert_selection(required: true, draft: false, attempt: 1, expected: false,
                     source: "https://example.com/source-job")
  end
end
