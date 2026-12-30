{-# LANGUAGE OverloadedStrings #-}

-- Exercise the private failure boundaries with the real CLI renderer. No
-- debug switches, injection parameters or test paths enter the public API.
module Main (main) where

import AI4X.CLI.Command (Format (..))
import AI4X.CLI.Output (render)
import AI4X.Project.Internal.Result
import AI4X.Project.Internal.Target (checkTarget)
import AI4X.Project.Internal.Template (verify)
import AI4X.Project.Internal.Write (Step (..), writeWith)
import Control.Exception (ErrorCall (..), throwIO)
import Control.Monad (unless)
import Data.List (isInfixOf, isPrefixOf)
import System.Directory (createDirectory, renameFile)
import System.Exit (ExitCode (..))
import System.IO.Temp (withSystemTempDirectory)
import System.Process (callProcess)

main :: IO ()
main = withSystemTempDirectory "spawn-faults" $ \parent -> do
  let run name hook = do
        let root = parent ++ "/" ++ name
        createDirectory root
        callProcess "git" ["init", "-q", root]
        status <- checkTarget root >>= either (fail . show) pure
        writeWith (hook root) root status
          [("doc/README", "guide"), ("README.md", "old"), ("src/main", "main"), ("last", "end")]
      stop (Create "last") = fail "simulated full volume"
      stop _ = pure ()
  complete <- run "complete" (const stop)
  check complete "write_failed" ",\"rollback\":\"complete\"" ["Rollback complete"]
  uncertain <- run "root" $ \_ step -> case step of
    VerifyRoot -> fail "root unavailable"
    _ -> stop step
  check uncertain "write_failed" (incomplete [(".", "unverified")]) ["Rollback incomplete", ". could not be verified"]
  mixed <- run "mixed" $ \root step -> case step of
    Create "last" -> do
      writeFile (root ++ "/README.md") "new"
      writeFile (root ++ "/doc/foreign") "user"
      renameFile (root ++ "/doc/README") (root ++ "/doc/replaced")
      writeFile (root ++ "/doc/README") "guide"
      stop step
    Remove "src/main" -> fail "denied"
    _ -> pure ()
  check mixed "write_failed"
    (incomplete [("README.md", "modified"), ("doc", "not_empty"), ("doc/README", "foreign"),
                 ("doc/foreign", "foreign"), ("doc/replaced", "foreign"), ("src", "not_empty"),
                 ("src/main", "removal_failed")])
    ["README.md was modified", "doc is not empty", "doc/README is foreign", "doc/foreign is foreign",
     "doc/replaced is foreign", "src is not empty", "src/main could not be removed"]
  child <- run "child" $ \_ step -> case step of
    Inspect "README.md" -> fail "child unavailable"
    _ -> stop step
  check child "write_failed" (incomplete [("README.md", "unverified")]) ["README.md could not be verified"]
  internal <- run "internal" $ \_ step -> case step of
    Create "last" -> throwIO (ErrorCall "unexpected")
    _ -> pure ()
  check internal "internal_error" ",\"rollback\":\"complete\"" ["Unexpected", "Rollback complete"]
  case verify ("0.1", ("", ""), []) of
    Left why -> check (Failed why NotAttempted) "template_unavailable" "" ["template unavailable"]
    Right _ -> fail "accepted an empty template"

incomplete :: [(String, String)] -> String
incomplete entries = ",\"rollback\":\"incomplete\",\"remaining\":[" ++ foldr join "" entries ++ "]"
  where
    join (path, reason) tailText =
      "{\"path\":\"" ++ path ++ "\",\"reason\":\"" ++ reason ++ "\"}" ++
      (if null tailText then "" else "," ++ tailText)

check :: SpawnResult -> String -> String -> [String] -> IO ()
check result code extra details = do
  let (exit, out, err) = render Json (Just "./yap") "" result
      (humanExit, humanOut, humanErr) = render Human (Just "./yap") "" result
      expected = "{\"status\":\"error\",\"code\":\"" ++ code ++ "\",\"path\":\"./yap\"" ++ extra ++ "}\n"
      fits line = length line <= 60 && any (\prefix -> prefix `isPrefixOf` line)
        ["[ai4X|error]: ", "[ai4X|info]: ", "[ai4X|warn]: ", replicate 13 ' ']
  unless (err == humanErr && all fits (lines err)
          && exit /= ExitSuccess && humanExit == exit && null humanOut && out == expected
          && all (\s -> s `isInfixOf` humanErr && s `isInfixOf` err) ("`./yap`." : details)) $
    fail (show (result, out, humanErr))
