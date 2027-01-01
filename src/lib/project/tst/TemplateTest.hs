{-# LANGUAGE OverloadedStrings #-}

module TemplateTest (tests) where

import AI4X.Project.Internal.Host qualified as Host
import AI4X.Project.Internal.Result (Failure (TemplateUnavailable))
import AI4X.Project.Internal.Template (template, verify)
import AI4X.Project.Internal.TemplateEmbed (seal)
import Control.Monad (forM_, unless)
import Data.ByteString.Char8 qualified as ASCII
import Data.Either (isLeft)
import Data.Foldable (toList)
import Data.List.NonEmpty (NonEmpty (..))
import qualified Data.ByteString as BS

tests :: IO ()
tests = do
  adapterTests
  files <- either (fail . show) pure template
  let find path = maybe (fail ("missing " <> path)) pure (lookup path files)
  entry <- find "AGENTS.md"
  other <- find ".github/copilot-instructions.md"
  let command = "python3 -I -B -S .ai4x/utl/status.py"
  unless (not ("---" `BS.isPrefixOf` entry) && command `BS.isInfixOf` entry &&
          not ("`view`" `BS.isInfixOf` entry)) $
    fail "expected a plain shared entry with the status command"
  -- Copilot already loads AGENTS.md. An @ import expands it a second time.
  unless (all (`BS.isInfixOf` other) ["`AGENTS.md`", "stop without a tool call"] &&
          not (any (`BS.isInfixOf` other) [command, ".ai4x/", "@", "`view`"])) $
    fail "Copilot must supplement the root entry without repeating or importing it"
  let specialist = snd (BS.breakSubstring "On specialist assignments" other)
  unless (all (`BS.isInfixOf` specialist) ["including follow-ups", "use a permitted command tool", "task check"] &&
          all (`BS.isInfixOf` other) ["`ai4x-worker`", "result.task", "Never transcribe"] &&
          all (`BS.isInfixOf` entry) ["--prepare", "--task <id>"] &&
          not ("project-read_file" `BS.isInfixOf` other)) $
    fail "expected shared task activation and a tool-independent Copilot supplement"
  _ <- find ".ai4x/utl/status.py"
  _ <- find ".ai4x/release.json"
  let base = filter ((/= ".ai4x/release.json") . fst) files
      change (".ai4x/BEHAVIOR.md", body) = (".ai4x/BEHAVIOR.md", body <> "\nA new working agreement.\n")
      change file = file
      next = map change base
      first = seal "0.1" base
      second = seal "0.1" next
      later = seal "0.2" base
  unless (first /= second && first /= later) $ fail "release identity did not change"
  unless (verify ("0.1", first, next) == Left TemplateUnavailable &&
          verify ("0.1", first, drop 1 base) == Left TemplateUnavailable &&
          verify ("0.1", first, []) == Left TemplateUnavailable) $
    fail "damaged or missing input accepted"
  unless (verify ("0.1", first, base) == Right (first : base) &&
          verify ("0.1", second, next) == Right (second : next)) $
    fail "material did not match its release"

-- A new adapter can contribute several files without changing the port.
-- Collisions must fail before the writer creates even a parent directory.
adapterTests :: IO ()
adapterTests = do
  let inputs = [(p, "resource") | p <- [".ai4x/BEHAVIOR.md", ".ai4x/CONTEXT.md",
                                        ".ai4x/TEAM.md", ".ai4x/utl/status.py", "README.md"]]
      single = const (("ENTRY.md", "plain") :| [])
      multiple entry = (".sample/start", Host.guidance entry) :|
        [(".sample/index", ASCII.pack (unlines (toList (Host.startup entry))))]
      run adapters = Host.project adapters "shared" inputs
  files <- either fail pure (run (single :| [multiple]))
  unless (run (multiple :| [single]) == Right files &&
          lookup ".sample/start" files == Just "shared" &&
          lookup ".sample/index" files == Just ".ai4x/BEHAVIOR.md\n.ai4x/CONTEXT.md\n.ai4x/TEAM.md\n") $
    fail "host adapter output depends on registration order or missed an input"
  forM_ ["ENTRY.md", "entry.md", "README.md", ".sample", ".Sample/other", "ENTRY.md/nested",
         "../escape", "/absolute", ".git/config", ".AI4X/foreign"] $ \path ->
    unless (isLeft (run (single :| [multiple, const ((path, "other") :| [])]))) $
      fail ("unexpected host path accepted: " <> path)
  unless (isLeft (Host.project (single :| []) "shared" (drop 1 inputs))) $
    fail "accepted an incomplete startup route"
