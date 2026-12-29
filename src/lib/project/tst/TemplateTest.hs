{-# LANGUAGE OverloadedStrings #-}

module TemplateTest (tests) where

import AI4X.Project.Internal.Result (Failure (TemplateUnavailable))
import AI4X.Project.Internal.Template (template, verify)
import AI4X.Project.Internal.TemplateEmbed (seal)
import Control.Monad (unless)
import qualified Data.ByteString as BS

tests :: IO ()
tests = do
  files <- either (fail . show) pure template
  let find path = maybe (fail ("missing " <> path)) pure (lookup path files)
  entry <- find "AGENTS.md"
  other <- find ".github/copilot-instructions.md"
  unless (entry == other && ".ai4x/BEHAVIOR.md" `BS.isInfixOf` entry) $
    fail "host routes diverged"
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
