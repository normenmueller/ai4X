module Main (main) where

import Control.Monad (unless)
import Data.List (isInfixOf)
import System.Directory (listDirectory)
import System.Exit (ExitCode (..))
import System.FilePath ((</>))
import System.IO.Temp (withSystemTempDirectory)
import System.Process (CreateProcess (cwd), proc, readCreateProcessWithExitCode)

main :: IO ()
main = withSystemTempDirectory "ai4x-cli-test" $ \workspace -> do
  let marker = workspace </> "project.txt"
      run args = readCreateProcessWithExitCode ((proc "ai4x" args) {cwd = Just workspace}) ""
  writeFile marker "project-owned\n"

  noArgs <- run []
  withHelp <- run ["--help"]
  check "empty invocation and --help produce identical output" (noArgs == withHelp)
  let (status, overview, errors) = withHelp
  check "help succeeds on stdout" (status == ExitSuccess && null errors)
  check "help starts with the product and usage" $
    take 3 (lines overview) == ["ai4X - AI for Everything", "", "Usage: ai4x <command> [<args>]"]
  mapM_
    (\entry -> check ("missing help entry: " ++ entry) (entry `elem` lines overview))
    [ "  spawn        Spawn a fit-for-purpose Agentic Constellation",
      "               for your project.",
      "  --help       Show this help",
      "  --version    Show version information",
      "See 'ai4x <command> --help' for more information."
    ]

  -- The shell filters the unfinished word. The count separates words before and after the cursor.
  let complete args = between args []
      between before after expected = do
        result <- run ("--complete" : show (length before) : before ++ after)
        check ("completion for " ++ show (before, after) ++ ": " ++ show result) $
          result == (ExitSuccess, unlines expected, "")
  complete [] ["spawn", "--help", "--version"]
  complete ["spawn"] ["--bare", "--json", "--help", ":directory"]
  complete ["spawn", "--json", "--bare"] ["--help", ":directory"]
  complete ["spawn", "--bare", "--"] [":directory"]
  complete ["spawn", "--bare", "--", "-demo"] []
  complete ["spawn", "--bare", "./My Project"] ["--json", "--help"]
  complete ["spawn", "--bare", "."] ["--json", "--help"]
  complete ["spawn", "--help"] []
  complete ["spawn", "--bad"] []
  complete ["other"] []
  between ["spawn"] ["--bare"] ["--json", "--help", ":directory"]
  between ["spawn", "--bare"] ["./target"] ["--json", "--help"]
  between ["spawn"] ["--", "--bare"] ["--bare", "--json", "--help"]
  between ["spawn", "--"] ["-demo"] []

  version <- run ["--version"]
  check "version identifies the release exactly" $
    version == (ExitSuccess, "ai4X, v0.1, (C) 2026 nemron\n", "")

  (invalid, output, diagnostic) <- run ["--unknown"]
  check "unknown option fails with usage and names the option on stderr" $
    invalid /= ExitSuccess && null output && all (`isInfixOf` diagnostic) ["--unknown", "Usage:"]
  files <- listDirectory workspace
  contents <- readFile marker
  check "working directory and project file are preserved" $
    files == ["project.txt"] && contents == "project-owned\n"

check :: String -> Bool -> IO ()
check expectation condition = unless condition (fail expectation)
