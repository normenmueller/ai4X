-- | Render a single library result. JSON and human output share the failure
-- classification, rollback evidence and exit decision.
module AI4X.CLI.Output (render) where

import AI4X.CLI.Command (Format (..))
import AI4X.CLI.Options (usage)
import AI4X.Project
import Data.Char (isControl, ord)
import Data.List (intercalate)
import qualified Data.List.NonEmpty as NE
import Numeric (showHex)
import System.Exit (ExitCode (..))

-- | Exit, stdout and stderr. Syntax details come from the parser only.
render :: Format -> Maybe FilePath -> String -> SpawnResult -> (ExitCode, String, String)
render format path syntax result = (exit, output, diagnostic)
  where
    name = maybe "" display path
    (exit, status, code, message, rollback) = case result of
      ProjectCreated -> (ExitSuccess, "success", "project_created", "", NotAttempted)
      Rejected why ->
        let (key, remedy) = rejection why
         in (ExitFailure 1, "error", key, remedy, NotAttempted)
      Failed why cleanup ->
        let (key, remedy) = failure why
         in (ExitFailure 1, "error", key, remedy, cleanup)
    rejection MissingOption = ("missing_option", syntax)
    rejection MissingTarget = ("missing_target", syntax)
    rejection InvalidArguments = ("invalid_arguments", syntax)
    rejection TargetNotFound = ("target_not_found", name ++ " does not exist. Create the directory and initialize a fresh Git repository there.")
    rejection InvalidTarget = ("invalid_target", name ++ " is not a suitable working tree root. Choose the root of a fresh non-bare Git repository.")
    rejection TargetNotEmpty = ("target_not_empty", name ++ " is not empty. Choose a fresh Git repository without commits, index entries or other files.")
    rejection GitUnavailable = ("git_unavailable", "Git is unavailable for " ++ name ++ ". Make Git available on PATH and retry.")
    rejection NoGitRepository = ("no_git_repository", name ++ " is outside a Git repository. Run git init in that directory first.")
    rejection TargetCheckFailed = ("target_check_failed", "Cannot verify the working tree at " ++ name ++ ". Check access and Git metadata before retrying.")
    failure TemplateUnavailable = ("template_unavailable", "Project template unavailable for " ++ name ++ ". Check the installed release.")
    failure WriteFailed = ("write_failed", "Cannot write project files in " ++ name ++ ". Check access, free space and the open file limit.")
    failure InternalError = ("internal_error", "Unexpected project creation error in " ++ name ++ ". Inspect the target and report the failure.")
    output = case format of
      Human -> case exit of
        ExitSuccess -> unlines
          [ "[ai4X|info]: Project created at " ++ maybe "" location path ++ ".",
            "[ai4X|info]: Review the files, then stage and commit your selection including Project Memory and provenance."
          ]
        ExitFailure _ -> ""
      Json -> object ([("status", quote status), ("code", quote code)]
                      ++ [("path", quote p) | Just p <- [path]] ++ fields) ++ "\n"
    diagnostic = case exit of
      ExitSuccess -> ""
      ExitFailure _ -> unlines (("[ai4X|error]: " ++ message ++ hint) : details)
    hint = if null syntax then "" else " " ++ usage
    (fields, details) = case rollback of
      NotAttempted -> ([], [])
      Complete -> ([("rollback", quote "complete")], ["[ai4X|info]: Rollback complete. The original working tree was restored."])
      Incomplete entries ->
        ( [("rollback", quote "incomplete"), ("remaining", array (map entry (NE.toList entries)))],
          "[ai4X|warn]: Rollback incomplete. Inspect these entries before retrying:" : map explain (NE.toList entries)
        )
    entry (Remaining p why) = object [("path", quote (relativePath p)), ("reason", quote (fst (reason why)))]
    explain (Remaining p why) = "[ai4X|warn]: " ++ display (relativePath p) ++ " " ++ snd (reason why)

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
