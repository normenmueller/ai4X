-- | Top-level argument parsing and process output for the ai4X client.
module AI4X.CLI (runCLI) where

import Control.Applicative ((<|>))
import Data.Version (showVersion)
import Options.Applicative (ParserInfo, execParser, flag', help, info, long)
import Paths_ai4x_cli (version)

data Display = Overview | Version

runCLI :: IO ()
runCLI = do
  display <- execParser options
  case display of
    Overview -> putStr overview
    Version -> putStrLn ("ai4X, v" ++ showVersion version ++ ", (C) 2026 nemron")

options :: ParserInfo Display
options = info parser mempty
  where
    parser =
      flag' Overview (long "help" <> help "Show this help")
        <|> flag' Version (long "version" <> help "Show version information")
        <|> pure Overview

overview :: String
overview =
  unlines
    [ "ai4X - AI for Everything",
      "",
      "Usage: ai4x <command> [options]",
      "",
      "Commands:",
      "  init      Start a new project with an agent",
      "  inject    Add an agent to an existing project",
      "",
      "Options:",
      "  --help       Show this help",
      "  --version    Show version information"
    ]
