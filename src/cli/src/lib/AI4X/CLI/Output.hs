-- | Render a single library result. JSON and human output share the failure
-- classification, rollback evidence and exit decision.
module AI4X.CLI.Output (render, parserError) where

import AI4X.CLI.Command (Format (..))
import AI4X.CLI.Options (usage)
import AI4X.Project
import Data.Char (isControl, ord)
import Data.List (intercalate, isPrefixOf)
import qualified Data.List.NonEmpty as NE
import Numeric (showHex)
import System.Exit (ExitCode (..))

info, warning, err :: String
info = "[ai4X|info]: "
warning = "[ai4X|warn]: "
err = "[ai4X|error]: "

-- Break at a phrase boundary. A path stays intact even if it exceeds
-- the available width on a line of its own.
pair :: String -> String -> String -> [String]
pair prefix a b
  | length prefix + length joined <= 60 = [joined]
  | otherwise = [a, b]
  where
    joined = a ++ " " ++ b

message :: String -> [String] -> String
message prefix parts = prefix ++ intercalate ('\n' : replicate (length prefix) ' ') parts

-- A parser's usage hint follows the error, on the same stream. Never
-- interpret the first line as a hint: it can start with a supplied path.
errorMessage :: [String] -> String
errorMessage (first : rest)
  | (more, hint : extra) <- break ("Usage: ai4x " `isPrefixOf`) rest =
      message err (first : more) ++ "\n" ++ message alignedInfo (hint : extra)
  where
    alignedInfo = info ++ replicate (length err - length info) ' '
errorMessage parts = message err parts

-- Bound user-supplied option text only, never a project path.
brief :: String -> String
brief s | length s > limit = take (limit - 3) s ++ "..."
        | otherwise = s
  where limit = 60 - length err

parserError :: [String] -> String -> String
parserError args diagnostic = errorMessage parts ++ "\n"
  where
    parts
      | any (any needsEscape) args = ["Invalid control character in argument.", "Usage: ai4x <command> [<args>]"]
      | otherwise = map brief (filter (not . null) (lines diagnostic))

-- | Exit, stdout and stderr. Syntax details come from the parser only.
render :: Format -> Maybe FilePath -> String -> SpawnResult -> (ExitCode, String, String)
render format path syntax result = (exit, output, diagnostic)
  where
    locationAtEnd = maybe "" location path ++ "."
    (exit, status, code, report, rollback) = case result of
      ProjectCreated -> (ExitSuccess, "success", "project_created", [], NotAttempted)
      Rejected why ->
        let (key, remedy) = rejection why
         in (ExitFailure 1, "error", key, remedy, NotAttempted)
      Failed why cleanup ->
        let (key, remedy) = failure why
         in (ExitFailure 1, "error", key, remedy, cleanup)
    syntaxError key = (key, [brief syntax, usage])
    atTarget issue = pair err (maybe "" display path) issue
    problem issue = pair err issue locationAtEnd
    rejection MissingOption = syntaxError "missing_option"
    rejection MissingTarget = syntaxError "missing_target"
    rejection InvalidArguments = syntaxError "invalid_arguments"
    rejection TargetNotFound = ("target_not_found", atTarget "does not exist."
      ++ ["Create it and initialize a Git repository."])
    rejection InvalidTarget = ("invalid_target", atTarget "is not a suitable working tree root."
      ++ ["Use the root of a fresh non-bare Git repo."])
    rejection TargetNotEmpty = ("target_not_empty", atTarget "is not empty."
      ++ ["Choose a fresh Git repository without", "commits, staged changes or other files."])
    rejection GitUnavailable = ("git_unavailable", problem "Git is unavailable for"
      ++ ["Make Git available on PATH and retry."])
    rejection NoGitRepository = ("no_git_repository", atTarget "is outside a Git repository."
      ++ ["Run git init in that directory first."])
    rejection TargetCheckFailed = ("target_check_failed", problem "Cannot verify the working tree at"
      ++ ["Check access and Git metadata before retrying."])
    failure TemplateUnavailable = ("template_unavailable", problem "Project template unavailable for"
      ++ ["Check the installed release."])
    failure WriteFailed = ("write_failed", problem "Cannot write project files in"
      ++ ["Check access, free space and the limit", "on open files."])
    failure InternalError = ("internal_error", problem "Unexpected project creation error in"
      ++ ["Inspect the target and report the failure."])
    output = case format of
      Human -> case exit of
        ExitSuccess -> unlines
          [ message info (pair info "Project created at" locationAtEnd),
            info ++ "See \"Getting started with ai4X\" in `README.md`.",
            info ++ "Review, stage and commit your changes.",
            info ++ "Include Project Memory and provenance."
          ]
        ExitFailure _ -> ""
      Json -> object ([("status", quote status), ("code", quote code)]
                      ++ [("path", quote p) | Just p <- [path]] ++ fields) ++ "\n"
    diagnostic = case exit of
      ExitSuccess -> ""
      ExitFailure _ -> unlines (errorMessage report : details)
    (fields, details) = case rollback of
      NotAttempted -> ([], [])
      Complete -> ([("rollback", quote "complete")], [info ++ "Rollback complete. Working tree restored."])
      Incomplete entries ->
        ( [("rollback", quote "incomplete"), ("remaining", array (map entry (NE.toList entries)))],
          message warning ["Rollback incomplete.", "Inspect these entries before retrying."] : map explain (NE.toList entries)
        )
    entry (Remaining p why) = object [("path", quote (relativePath p)), ("reason", quote (fst (reason why)))]
    explain (Remaining p why) = message warning (pair warning (display (relativePath p)) (snd (reason why)))

reason :: Reason -> (String, String)
reason Modified = ("modified", "was modified.")
reason Foreign = ("foreign", "is foreign or replaced.")
reason NotEmpty = ("not_empty", "is not empty.")
reason RemovalFailed = ("removal_failed", "could not be removed.")
reason Unverified = ("unverified", "could not be verified.")

-- Separate the path from sentence punctuation. Fall back to an escaped
-- string when the path contains the delimiter or a terminal control.
location :: FilePath -> String
location p
  | '`' `elem` p || any needsEscape p = show p
  | otherwise = "`" ++ p ++ "`"

-- Unicode line and paragraph separators are not classified as controls.
needsEscape :: Char -> Bool
needsEscape c = isControl c || c == '\x2028' || c == '\x2029'

display :: FilePath -> String
display p | any needsEscape p = show p
          | otherwise = p

-- The wire format uses only objects, arrays and strings. Encode non-ASCII
-- scalars as JSON escapes as well, even with an ASCII process locale.
object :: [(String, String)] -> String
object fields = "{" ++ intercalate "," [quote k ++ ":" ++ v | (k, v) <- fields] ++ "}"

array :: [String] -> String
array values = "[" ++ intercalate "," values ++ "]"

quote :: String -> String
quote s = "\"" ++ concatMap escape s ++ "\""
  where
    escape '"' = "\\\""
    escape '\\' = "\\\\"
    escape c
      | c >= ' ' && c <= '~' = [c]
      | n <= 0xffff = unit n
      | otherwise = unit (0xd800 + hi) ++ unit (0xdc00 + lo)
      where
        n = ord c
        (hi, lo) = (n - 0x10000) `divMod` 1024
    unit n = let hex = showHex n "" in "\\u" ++ replicate (4 - length hex) '0' ++ hex
