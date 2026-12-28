# Resolve the durable history used for offline evidence after a squash into trunk.
require 'json'
require 'open3'

module IntegrationHistory
  def self.commit(ref)
    out, _, status = Open3.capture3('git', 'rev-parse', '--verify', "#{ref}^{commit}")
    out.strip if status.success?
  end

  def self.trunk
    # Match a hosted PR event to this actual synthetic merge, even in a detached checkout.
    if ENV['GITHUB_ACTIONS'] == 'true'
      if ENV['GITHUB_EVENT_NAME'] == 'pull_request' && ENV['GITHUB_SHA'] == commit('HEAD')
        begin
          event = JSON.parse(File.read(ENV.fetch('GITHUB_EVENT_PATH')))
          base = event.dig('pull_request', 'base')
          head = event.dig('pull_request', 'head', 'sha')
          return base['sha'] if base.is_a?(Hash) && base['ref'] == 'trunk' &&
                                base['sha'].to_s.match?(/\A[0-9a-f]{40}\z/) && base['sha'] == commit('HEAD^1') &&
                                head.to_s.match?(/\A[0-9a-f]{40}\z/) && head == commit('HEAD^2')
        rescue JSON::ParserError, SystemCallError, KeyError
          # An independently identifiable trunk ref can still supply the offline evidence.
        end
      elsif ENV['GITHUB_REF'] == 'refs/heads/trunk' && ENV['GITHUB_SHA'] == commit('HEAD')
        return ENV['GITHUB_SHA']
      end
    end

    commit('refs/remotes/origin/trunk') || commit('refs/heads/trunk')
  end
end
