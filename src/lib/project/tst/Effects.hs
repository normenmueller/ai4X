{-# LANGUAGE OverloadedStrings #-}

module Effects (tests) where

import AI4X.Project.Internal.Result
import AI4X.Project.Internal.Target (checkTarget)
import AI4X.Project.Internal.Write (Step (..), writeProject, writeWith)
import Control.Exception (ArithException (DivideByZero), throwIO)
import Control.Monad (unless, when)
import Data.ByteString qualified as BS
import Data.List (isPrefixOf)
import Data.List.NonEmpty (NonEmpty (..))
import System.Directory (createDirectory, createDirectoryLink, doesPathExist, listDirectory, removeFile, renameDirectory)
import System.Environment (getEnvironment)
import System.FilePath ((</>))
import System.IO.Temp (withSystemTempDirectory)
import System.Posix.Files (getFileStatus)
import System.Process (CreateProcess (env), proc, readCreateProcess)

expect :: (Eq a, Show a) => a -> a -> IO ()
expect expected actual = unless (actual == expected) $
  fail ("expected " ++ show expected ++ ", got " ++ show actual)

-- Use a lightweight fixture for rollback. A marker catches changes to the
-- reserved subtree even when failure interrupts a partially written tree.
fixture :: (FilePath -> IO ()) -> IO ()
fixture test = withSystemTempDirectory "ai4x-effects" $ \root -> do
  let config = root </> ".git/config"
  createDirectory (root </> ".git")
  BS.writeFile config "original"
  test root
  BS.readFile config >>= expect "original"

tests :: IO ()
tests = do
  gitChecks
  let files = [(name, "generated") | name <-
        ["A", "B", "C", "D", "E", "doc/example", "src/lib/ok", "last"]]
      run root hook = do
        original <- getFileStatus root
        writeWith hook root original files
      stop (Create "last") = fail "simulated write failure"
      stop _ = pure ()
      remaining name = Remaining (RelativePath name)
      incomplete = Failed WriteFailed . Incomplete

  fixture $ \root -> do
    run root stop >>= expect (Failed WriteFailed Complete)
    listDirectory root >>= expect [".git"]
    original <- getFileStatus root
    writeProject root original files >>= expect ProjectCreated
    BS.readFile (root </> "src/lib/ok") >>= expect "generated"

  fixture $ \root -> do
    let at = (root </>)
        replace name = removeFile (at name) >> BS.writeFile (at name) "generated"
        fault step = case step of
          Create "last" -> do
            BS.writeFile (at "A") "edited"
            replace "B"
            BS.writeFile (at "doc/other") "personal"
            stop step
          Inspect "C" -> fail "cannot inspect"
          Remove "D" -> fail "cannot remove"
          Remove "E" -> replace "E"
          _ -> pure ()
    run root fault >>= expect (incomplete (remaining "A" Modified :|
      [remaining "B" Foreign, remaining "C" Unverified, remaining "D" RemovalFailed,
       remaining "E" Foreign, remaining "doc" NotEmpty, remaining "doc/other" Foreign]))
    BS.readFile (at "A") >>= expect "edited"
    BS.readFile (at "doc/other") >>= expect "personal"
    mapM_ (\name -> BS.readFile (at name) >>= expect "generated") ["B", "C", "D", "E"]
    doesPathExist (at "src") >>= expect False
    doesPathExist (at "doc/example") >>= expect False

  fixture $ \root -> do
    let fault VerifyRoot = fail "root cannot be checked"
        fault step = stop step
    run root fault >>= expect (incomplete (remaining "." Unverified :| []))
    listDirectory root >>= expect [".git"]

  fixture $ \root -> do
    let fault (Inspect "C") = fail "child cannot be checked"
        fault step = stop step
    run root fault >>= expect (incomplete (remaining "C" Unverified :| []))

  fixture $ \root -> do
    let fault step = when (step == Create "last") (throwIO DivideByZero)
    run root fault >>= expect (Failed InternalError Complete)
    listDirectory root >>= expect [".git"]

  fixture $ \root -> withSystemTempDirectory "ai4x-outside" $ \outside -> do
    BS.writeFile (outside </> "example") "personal"
    let fault step = do
          when (step == Create "last") $ do
            renameDirectory (root </> "doc") (root </> "renamed")
            createDirectoryLink outside (root </> "doc")
          stop step
    run root fault >>= expect (incomplete (remaining "doc" Foreign :|
      [remaining "doc/example" Unverified, remaining "renamed" Foreign, remaining "renamed/example" Foreign]))
    BS.readFile (outside </> "example") >>= expect "personal"
    BS.readFile (root </> "renamed/example") >>= expect "generated"

  fixture $ \root -> fixture $ \other -> do
    original <- getFileStatus root
    writeProject other original files >>= expect (Rejected TargetCheckFailed)
    listDirectory other >>= expect [".git"]

-- A missing HEAD commit alone cannot establish that the repository is new.
gitChecks :: IO ()
gitChecks = withSystemTempDirectory "ai4x-preflight" $ \root -> do
  environment <- getEnvironment
  let inherited = filter (not . isPrefixOf "GIT_" . fst) environment
      isolated = [("GIT_CONFIG_NOSYSTEM", "1"), ("GIT_CONFIG_GLOBAL", "/dev/null")] ++ inherited
      git args = readCreateProcess ((proc "git" ("-C" : root : args)) {env = Just isolated}) ""
      check path result = checkTarget path >>= expect result . fmap (const ())
  _ <- git ["init", "-q"]
  check root (Right ())
  let lock = root </> ".git/index.lock"
  BS.writeFile lock ""
  check root (Left TargetCheckFailed)
  removeFile lock
  withSystemTempDirectory "ai4x-redirect" $ \other -> do
    writeFile (other </> ".git") ("gitdir: " ++ root ++ "/.git\n")
    check other (Left TargetCheckFailed)
  tree <- takeWhile (/= '\n') <$> git ["mktree"]
  _ <- git ["-c", "user.name=Tester", "-c", "user.email=test@example.invalid",
            "commit-tree", tree, "-m", "Unreachable"]
  check root (Left TargetNotEmpty)
