-- | Process entry point for the ai4X command-line client.
module AI4X.CLI (runCLI) where

import AI4X.CLI.Command (Command (..))
import AI4X.CLI.Options (overview, parseCommand, spawnHelp)
import AI4X.CLI.Output (parserError, render)
import AI4X.Project (SpawnResult (Rejected), spawnBare)
import Data.Version (showVersion)
import GHC.IO.Encoding (setFileSystemEncoding, utf8)
import Options.Applicative (ParserResult (Failure), handleParseResult, renderFailure)
import Paths_ai4x_cli (version)
import System.Environment (getArgs)
import System.Exit (exitWith)
import System.IO (hPutStr, hSetEncoding, stderr, stdout)
import System.Posix.Signals (Handler (Ignore), installHandler, sigXFSZ)

versionLine :: String
versionLine = "ai4X, v" ++ showVersion version ++ ", (C) 2026 nemron"

-- | Parse process arguments, run at most one operation and deliver its result.
runCLI :: IO ()
runCLI = do
  setFileSystemEncoding utf8
  mapM_ (`hSetEncoding` utf8) [stdout, stderr]
  args <- getArgs
  command <- case parseCommand args of
    Failure failure ->
      let (diagnostic, status) = renderFailure failure "ai4x"
       in deliver (status, "", parserError args diagnostic)
    result -> handleParseResult result
  case command of
    ShowOverview -> putStr overview
    ShowVersion -> putStrLn versionLine
    ShowSpawnHelp -> putStr spawnHelp
    ShowCompletions choices -> mapM_ putStrLn choices
    BadSpawn format path why message -> deliver (render format path message (Rejected why))
    SpawnBare format path -> do
      -- Let the kernel report EFBIG as a write failure so rollback can run.
      _ <- installHandler sigXFSZ Ignore Nothing
      spawnBare path >>= deliver . render format (Just path) ""
  where
    deliver (status, out, err) = putStr out >> hPutStr stderr err >> exitWith status
