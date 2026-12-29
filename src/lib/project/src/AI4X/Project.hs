-- | Local project creation independent of a terminal or work provider.
module AI4X.Project
  ( spawnBare,
    SpawnResult (..), Rejection (..), Failure (..), Rollback (..),
    Remaining (..), RelativePath, relativePath, Reason (..),
  ) where

import AI4X.Project.Internal.Result
import AI4X.Project.Internal.Target (checkTarget)
import AI4X.Project.Internal.Template (template)
import AI4X.Project.Internal.Write (writeProject)
import Control.Exception (SomeAsyncException, SomeException, catch, fromException, throwIO)

-- | Create a project using the template embedded at build time.
--
-- Pass one nonempty path, absolute or relative to the process working directory.
-- There is no shell expansion. The caller supplies an existing, empty Git
-- working tree at its root, without commits or index entries. Git must be
-- on PATH. Require a direct @.git/@ directory and an unborn local branch.
-- Indirect metadata, config includes, locks and split indexes can prevent
-- verification. Use a fresh, independent repository in that case. Keep that
-- directory and the process working directory stable during this operation.
--
-- Checks run locally before writing. The operation never changes Git
-- metadata or contacts a provider. Git setup, staging, commits and review
-- belong to the caller. A 'Rejected' result requires correcting the input or
-- prerequisites. On generation failure inspect 'Failed' for the original
-- cause and cleanup outcome. Inspect every 'Incomplete' entry before retrying.
-- Cleanup preserves foreign, modified and unverifiable entries. It only
-- removes empty directories. Each generated entry holds an open descriptor
-- until completion. Cleanup is best effort against concurrent changes, cancellation
-- or process termination. Asynchronous exceptions propagate.
spawnBare :: FilePath -> IO SpawnResult
spawnBare path = prepare `catch` unexpected
  where
    prepare = do
      target <- checkTarget path
      case target of
        Left rejection -> pure (Rejected rejection)
        Right root -> case template of
          Left failure -> pure (Failed failure NotAttempted)
          Right files -> writeProject path root files
    unexpected :: SomeException -> IO SpawnResult
    unexpected err = case fromException err :: Maybe SomeAsyncException of
      Just _ -> throwIO err
      Nothing -> pure (Failed InternalError NotAttempted)
