module AI4X.Project.Internal.Target (checkTarget) where

import AI4X.Project.Internal.Result (Rejection (..))
import Control.Monad (unless)
import Data.List (isPrefixOf)
import System.Directory (findExecutable, listDirectory, makeAbsolute)
import System.Environment (getEnvironment)
import System.Exit (ExitCode (..))
import System.FilePath ((</>))
import System.IO.Error (catchIOError, isDoesNotExistError)
import System.Posix.Files (FileStatus, getFileStatus, getSymbolicLinkStatus, isDirectory, isRegularFile)
import System.Process (CreateProcess (..), proc, readCreateProcessWithExitCode)

-- | Return the identity of the checked root so the writer can detect a swap.
-- Keep absence, a confirmed unsuitable target and failed probes distinct.
checkTarget :: FilePath -> IO (Either Rejection FileStatus)
checkTarget "" = pure (Left MissingTarget)
checkTarget path
  | '\0' `elem` path = pure (Left InvalidTarget)
  | otherwise = catchIOError check (const (pure (Left TargetCheckFailed)))
  where
    check = do
      target <- catchIOError (Just <$> getFileStatus path) $ \err ->
        if isDoesNotExistError err then pure Nothing else ioError err
      case target of
        Nothing -> pure (Left TargetNotFound)
        Just root
          | not (isDirectory root) -> pure (Left InvalidTarget)
          | otherwise -> do
              git <- findExecutable "git"
              case git of
                Nothing -> pure (Left GitUnavailable)
                Just executable -> do
                  program <- makeAbsolute executable
                  result <- probe program path
                  pure (root <$ result)

-- Git can follow a shared directory, a dangling index link or a config
-- include into the files we are about to create. Reject indirect metadata
-- before asking Git to interpret it. Avoid traversing an object database
-- when the target already contains user files.
directMetadata :: FilePath -> IO Bool
directMetadata root = do
  metadata <- getSymbolicLinkStatus root
  if not (isDirectory metadata) then pure False else do
    names <- listDirectory root
    if any (`elem` names) ["commondir", "config.worktree"] then pure False else do
      mapM_ (inspect . (root </>)) names
      pure True
  where
    inspect path = do
      unless (path /= root </> "objects/info/alternates") (fail "shared object storage")
      status <- getSymbolicLinkStatus path
      if isDirectory status
        then listDirectory path >>= mapM_ (inspect . (path </>))
        else unless (isRegularFile status) (fail "indirect Git metadata")

-- Ignore inherited repository, index, config and tracing overrides. Disable
-- optional locks, hooks, filesystem monitors and network access to promisor
-- remotes. A Git error or warning is never evidence of an empty index.
probe :: FilePath -> FilePath -> IO (Either Rejection ())
probe program path = do
  environment <- getEnvironment
  let overrides =
        [ ("LC_ALL", "C"),
          ("GIT_CONFIG_NOSYSTEM", "1"),
          ("GIT_CONFIG_GLOBAL", "/dev/null"),
          ("GIT_NO_LAZY_FETCH", "1"),
          ("GIT_ALLOW_PROTOCOL", ""),
          ("GIT_TERMINAL_PROMPT", "0"),
          ("GIT_OPTIONAL_LOCKS", "0")
        ]
      inherited = [(k, v) | (k, v) <- environment, k /= "LC_ALL", not ("GIT_" `isPrefixOf` k)]
      options = ["-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null"]
      run args = readCreateProcessWithExitCode
        ((proc program (options ++ args)) {cwd = Just path, env = Just (overrides ++ inherited)}) ""
      -- A repository with no refs can still contain an unreachable commit.
      objects = do
        answer <- run ["cat-file", "--batch-all-objects", "--batch-check=%(objecttype)"]
        case answer of
          (ExitSuccess, out, "")
            | "commit" `elem` lines out -> pure (Left TargetNotEmpty)
            | all (`elem` ["tree", "blob", "tag"]) (lines out) -> pure (Right ())
          _ -> pure (Left TargetCheckFailed)
      empty args next = do
        answer <- run args
        case answer of
          (ExitSuccess, "", "") -> next
          (ExitSuccess, _, "") -> pure (Left TargetNotEmpty)
          _ -> pure (Left TargetCheckFailed)
      unborn = do
        headRef <- run ["symbolic-ref", "--quiet", "HEAD"]
        case headRef of
          (ExitSuccess, name, "") | [ref] <- lines name, "refs/heads/" `isPrefixOf` ref -> do
            valid <- run ["check-ref-format", ref]
            if valid == (ExitSuccess, "", "") then objects else pure (Left TargetCheckFailed)
          _ -> pure (Left TargetCheckFailed)
      inspect = do
        -- Git can freshen a shared index even during a read-only query.
        files <- listDirectory (path </> ".git")
        if "index.lock" `elem` files || any ("sharedindex." `isPrefixOf`) files
          then pure (Left TargetCheckFailed)
          else empty ["rev-list", "--all", "--reflog", "--max-count=1"] $
            empty ["ls-files", "--cached", "-z"] unborn
  entries <- listDirectory path
  let marker = ".git" `elem` entries
  -- A redirect to a different repository cannot establish ownership.
  direct <- case entries of
    [".git"] -> do
      safe <- directMetadata (path </> ".git")
      if not safe then pure False else do
        -- Exit 1 with no output is the documented no-match result.
        includes <- run ["config", "--file", ".git/config", "--no-includes", "--get-regexp", "^(include|includeif)\\."]
        pure (includes == (ExitFailure 1, "", ""))
    _ | marker -> isDirectory <$> getSymbolicLinkStatus (path </> ".git")
      | otherwise -> pure True
  if not direct then pure (Left TargetCheckFailed) else do
    location <- run ["rev-parse", "--is-inside-work-tree", "--is-bare-repository", "--show-prefix", "--git-dir"]
    case location of
      (ExitFailure 128, "", "fatal: not a git repository (or any of the parent directories): .git\n")
        | not marker -> pure (Left (if null entries then NoGitRepository else TargetNotEmpty))
      (ExitSuccess, "true\nfalse\n\n.git\n", "")
        | entries == [".git"] -> inspect
        | marker -> pure (Left TargetNotEmpty)
      (ExitSuccess, output, "")
        | "false\n" `isPrefixOf` output || (not marker && "true\nfalse\n" `isPrefixOf` output) ->
            pure (Left InvalidTarget)
      _ -> pure (Left TargetCheckFailed)
