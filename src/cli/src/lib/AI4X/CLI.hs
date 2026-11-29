-- | Process entry point for the ai4X command-line client.
module AI4X.CLI (runCLI) where

import AI4X.CLI.Command (Command (..))
import AI4X.CLI.Options (parseCommand)
import AI4X.CLI.Output (overview, versionLine)
import Options.Applicative (handleParseResult)
import System.Environment (getArgs)

runCLI :: IO ()
runCLI = do
  args <- getArgs
  command <- handleParseResult (parseCommand args)
  case command of
    ShowOverview -> putStr overview
    ShowVersion -> putStrLn versionLine
