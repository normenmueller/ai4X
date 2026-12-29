-- | CLI syntax and its help. A bad spawn request still needs an output
-- format and the original positional target, even for an unknown flag.
module AI4X.CLI.Options (parseCommand, overview, spawnHelp, usage) where

import AI4X.CLI.Command (Command (..), Format (..))
import AI4X.Project (Rejection (..))
import Control.Applicative ((<|>))
import Data.Foldable (asum)
import Data.List (partition, (\\))
import Options.Applicative (ParserResult (Success), defaultPrefs, execParserPure, flag', help, info, long)

data Flag = Bare | JsonOutput | Help deriving stock (Eq)

flags :: [(String, Flag, String)]
flags =
  [ ("--bare", Bare, "Start a new project with Gertrud and all seven specialists."
        ++ "\n            Skip scouting and curation."),
    ("--json", JsonOutput, "Return the result as JSON."),
    ("--help", Help, "Show this help.")
  ]

option :: Flag -> String
option wanted = concat [name | (name, flag, _) <- flags, flag == wanted]

spawnName :: String
spawnName = "spawn"

globals :: [(String, Command, String)]
globals =
  [ ("help", ShowOverview, "Show this help"),
    ("version", ShowVersion, "Show version information")
  ]

parseCommand :: [String] -> ParserResult Command
parseCommand ("--complete" : wordsBeforeCursor) = Success (ShowCompletions (complete wordsBeforeCursor))
parseCommand (name : args) | name == spawnName = Success (parseSpawn args)
parseCommand args = execParserPure defaultPrefs (info parser mempty) args
  where
    parser = asum [flag' cmd (long name <> help description) | (name, cmd, description) <- globals]
      <|> pure ShowOverview

-- Parsing and completion must agree on when a dash belongs to a path.
data SpawnArgs = SpawnArgs [String] [FilePath] Bool

splitSpawn :: [String] -> SpawnArgs
splitSpawn args = SpawnArgs options (positions ++ drop 1 after) (null after)
  where
    (before, after) = break (== "--") args
    (options, positions) = partition isOption before
    isOption ('-' : _ : _) = True
    isOption _ = False

flagNames :: [String]
flagNames = [name | (name, _, _) <- flags]

-- Private shell protocol. Only constant words leave the CLI. The shell
-- filters the current token and handles directory lookup and quoting.
complete :: [String] -> [String]
complete [] = spawnName : ["--" ++ name | (name, _, _) <- globals]
complete (name : args)
  | name /= spawnName || not (null (used \\ flagNames)) = []
  | elem (option Help) used || length paths > 1 = []
  | otherwise = [flag | acceptFlags, flag <- flagNames \\ used] ++ [":directory" | null paths]
  where
    SpawnArgs used paths acceptFlags = splitSpawn args

parseSpawn :: [String] -> Command
parseSpawn args
  | bad : _ <- options \\ flagNames =
      invalid ("Unknown, repeated or malformed option " ++ show bad ++ ".")
  | has Help = ShowSpawnHelp
  | _ : _ : _ <- paths = invalid "Supply exactly one target path."
  | not (has Bare) = reject MissingOption ("Specify " ++ option Bare ++ " to select the team.")
  | Just path <- target = SpawnBare format path
  | otherwise = reject MissingTarget "Supply a non-empty target path. Use . for the current directory."
  where
    SpawnArgs options paths _ = splitSpawn args
    target = case paths of
      [path] | not (null path) -> Just path
      _ -> Nothing
    has flag = option flag `elem` options
    format = if has JsonOutput then Json else Human
    reject = BadSpawn format target
    invalid = reject InvalidArguments

spawnSummary :: String
spawnSummary = "Spawn a fit-for-purpose Agentic Constellation for your project."

invocation :: String
invocation = spawnName ++ " " ++ option Bare ++ " <path>"

usage :: String
usage = "Usage: ai4x " ++ invocation ++ " [" ++ option JsonOutput ++ "]"

overview :: String
overview = unlines $
  [ "ai4X - AI for Everything", "", "Usage: ai4x <command> [<args>]", "",
    "Commands:", "  " ++ spawnName ++ "        " ++ spawnSummary, "",
    "Options:"
  ]
    ++ ["  --" ++ name ++ replicate (11 - length name) ' ' ++ description | (name, _, description) <- globals]
    ++ ["", "See 'ai4x <command> --help' for more information."]

spawnHelp :: String
spawnHelp = unlines $
  ["Spawn an Agentic Constellation suited to your project's needs.", "", usage, "", "Options:"]
    ++ ["  " ++ name ++ "    " ++ description | (name, _, description) <- flags]
    ++ ["", "Example:", "  ai4x " ++ spawnName ++ " " ++ option Bare ++ " ."]
