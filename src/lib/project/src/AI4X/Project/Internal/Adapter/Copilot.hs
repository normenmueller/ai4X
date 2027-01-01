{-# LANGUAGE OverloadedStrings #-}

module AI4X.Project.Internal.Adapter.Copilot (render) where

import AI4X.Project.Internal.Host (Adapter)
import Data.List.NonEmpty (NonEmpty (..))

-- | Copilot CLI already includes the root entry in the same request.
-- Repeating the guidance or importing AGENTS.md would send it twice.
render :: Adapter
render _ = (".github/copilot-instructions.md", body) :| []
  where
    body = "# Copilot CLI entry\n\n"
      <> "Use the project entry supplied from the root `AGENTS.md`. "
      <> "If it is missing from your instructions, report the gap and stop without a tool call.\n\n"
      <> "For greetings, use the permitted command tool alone. The result already includes the startup files.\n\n"
      <> "When delegating, include the full root `AGENTS.md` text in the assignment. "
      <> "A subagent may receive only these instructions.\n\n"
      <> "For fresh tasks use `view` or another permitted project file reader in the listed order. "
      <> "Wait for each result. On specialist assignments, including follow-ups, "
      <> "use a permitted command tool for the root entry's task check before responding. "
      <> "If a required tool is unavailable, report the gap and stop.\n"
