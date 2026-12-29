-- | Closed vocabulary for callers. Only the implementation constructs paths.
module AI4X.Project.Internal.Result where

import Data.Char (toLower)
import Data.List.NonEmpty (NonEmpty)
import System.FilePath.Posix (isAbsolute, joinPath, splitDirectories)

-- | Only 'ProjectCreated' denotes success. A rejection precedes all writes.
data SpawnResult = ProjectCreated | Rejected Rejection | Failed Failure Rollback
  deriving stock (Eq, Show)

-- | Invalid request or unsatisfied local prerequisite. The CLI handles syntax.
data Rejection
  = MissingOption | MissingTarget | InvalidArguments
  | TargetNotFound | InvalidTarget | TargetNotEmpty
  | GitUnavailable | NoGitRepository | TargetCheckFailed
  deriving stock (Eq, Show)

-- | Original cause, preserved even when restoration succeeds.
data Failure = TemplateUnavailable | WriteFailed | InternalError
  deriving stock (Eq, Show)

-- | No cleanup needed, verified restoration, or a nonempty inspection list.
data Rollback = NotAttempted | Complete | Incomplete (NonEmpty Remaining)
  deriving stock (Eq, Show)

-- | An observed or uncertain entry below the supplied root.
data Remaining = Remaining RelativePath Reason
  deriving stock (Eq, Show)

-- | Why the entry needs inspection before another attempt.
data Reason = Modified | Foreign | NotEmpty | RemovalFailed | Unverified
  deriving stock (Eq, Show)

-- | A path interpreted from the target. The special root report is @.@.
newtype RelativePath = RelativePath FilePath
  deriving stock (Eq, Ord, Show)

-- | Read a reported path without exposing a record update that could
-- replace it with an absolute name or a path escaping the target.
relativePath :: RelativePath -> FilePath
relativePath (RelativePath path) = path

-- | Accept canonical child names only. This lexical check cannot attest
-- filesystem identity or rule out symlinks. The writer checks those on disk.
validateRelative :: FilePath -> Maybe RelativePath
validateRelative path
  | null path || isAbsolute path || '\0' `elem` path = Nothing
  | any invalid parts || joinPath parts /= path = Nothing
  | otherwise = Just (RelativePath path)
  where
    parts = splitDirectories path
    invalid part = map toLower part `elem` ["", ".", "..", ".git"]
