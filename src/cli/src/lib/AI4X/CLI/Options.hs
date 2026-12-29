-- | CLI syntax and its help. A bad spawn request still needs an output
-- format and the original positional target, even for an unknown flag.
module AI4X.CLI.Options (parseCommand, overview, spawnHelp, usage) where

import AI4X.CLI.Command (Command (..), Format (..))
import AI4X.Project (Rejection (..))
import Control.Applicative ((<|>))
import Data.List (partition, (\\))
import Options.Applicative (ParserResult (Success), defaultPrefs, execParserPure, flag', help, info, long)

data Flag = Bare | JsonOutput | Help deriving stock (Eq)

flags :: [(String, Flag, String)]
flags =
  [ ("--bare", Bare, "Start a new project with Gertrud"
        ++ "\n            and all seven specialists."
        ++ "\n            Skip scouting and curation."),
    ("--json", JsonOutput, "Return the result as JSON."),
    ("--help", Help, "Show this help.")
  ]

option :: Flag -> String
option wanted = concat [name | (name, flag, _) <- flags, flag == wanted]

parseCommand :: [String] -> ParserResult Command
parseCommand ("spawn" : args) = Success (parseSpawn args)
parseCommand args = execParserPure defaultPrefs (info parser mempty) args
  where
    parser =
      flag' ShowOverview (long "help" <> help "Show this help")
        <|> flag' ShowVersion (long "version" <> help "Show version information")
        <|> pure ShowOverview

parseSpawn :: [String] -> Command
parseSpawn args
  | bad : _ <- options \\ [name | (name, _, _) <- flags] =
      invalid ("Unknown, repeated or malformed option " ++ show bad ++ ".")
  | has Help = ShowSpawnHelp
  | _ : _ : _ <- paths = invalid "Supply exactly one target path."
  | not (has Bare) = reject MissingOption ("Specify " ++ option Bare ++ " to select the team.")
  | Just path <- target = SpawnBare format path
  | otherwise = reject MissingTarget "Supply a non-empty target path. Use . for the current directory."
  where
    (before, after) = break (== "--") args
    (options, positions) = partition isOption before
    isOption ('-' : _ : _) = True
    isOption _ = False
    paths = positions ++ drop 1 after
    target = case paths of
      [path] | not (null path) -> Just path
      _ -> Nothing
    has flag = option flag `elem` options
    format = if has JsonOutput then Json else Human
    reject = BadSpawn format target
    invalid = reject InvalidArguments

spawnSummary :: String
spawnSummary =
  "Spawn a fit-for-purpose Agentic Constellation"
    ++ "\n               for your project."

invocation :: String
invocation = "spawn " ++ option Bare ++ " <path>"

usage :: String
usage = "Usage: ai4x " ++ invocation ++ " [" ++ option JsonOutput ++ "]"

overview :: String
overview = unlines
  [ "ai4X - AI for Everything", "", "Usage: ai4x <command> [<args>]", "",
    "Commands:", "  spawn        " ++ spawnSummary, "",
    "Options:", "  --help       Show this help", "  --version    Show version information", "",
    "See 'ai4x <command> --help' for more information."
  ]

spawnHelp :: String
spawnHelp = unlines $
  ["Spawn an Agentic Constellation to fit your project's needs.", "", usage, "", "Options:"]
    ++ ["  " ++ name ++ "    " ++ description | (name, _, description) <- flags]
    ++ ["", "Example:", "  ai4x spawn " ++ option Bare ++ " ."]
