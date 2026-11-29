-- | Translate command-line arguments into a client request.
module AI4X.CLI.Options (parseCommand) where

import AI4X.CLI.Command (Command (..))
import Control.Applicative ((<|>))
import Options.Applicative (ParserResult, defaultPrefs, execParserPure, flag', help, info, long)

parseCommand :: [String] -> ParserResult Command
parseCommand = execParserPure defaultPrefs (info parser mempty)
  where
    parser =
      flag' ShowOverview (long "help" <> help "Show this help")
        <|> flag' ShowVersion (long "version" <> help "Show version information")
        <|> pure ShowOverview
