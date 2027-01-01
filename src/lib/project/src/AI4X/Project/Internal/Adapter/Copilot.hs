{-# LANGUAGE OverloadedStrings #-}

module AI4X.Project.Internal.Adapter.Copilot (assets, render) where

import AI4X.Project.Internal.Host (Adapter)
import Data.ByteString (ByteString)
import Data.List.NonEmpty (NonEmpty (..))

assets :: [FilePath]
assets = [".github/hooks/delegate.json", ".github/hooks/delegate.py", ".github/agents/ai4x-worker.agent.md"]

-- | Copilot CLI already includes the root entry in the same request.
-- Repeating the guidance or importing AGENTS.md would send it twice.
render :: [(FilePath, ByteString)] -> Adapter
render static _ = (".github/copilot-instructions.md", body) :| static
  where
    body = "# Copilot CLI entry\n\n"
      <> "Use the project entry supplied from the root `AGENTS.md`. "
      <> "If it is missing from your instructions, report the gap and stop without a tool call.\n\n"
      <> "For greetings, use the permitted command tool alone. The result already includes the startup files.\n\n"
      <> "Delegate only via `task` to `ai4x-worker` in sync mode. Build the first prompt line "
      <> "from the successful task check as `\"ai4x \" + result.task`. Never insert an Issue number, "
      <> "branch or role name. Put the complete brief and evidence on the following lines. "
      <> "The local hook supplies the project instructions and task check. Never transcribe them. "
      <> "If the receiver or hook is unavailable, stop.\n\n"
      <> "As primary agent, follow these steps. For fresh tasks use `view` or another permitted project file reader in the listed order. "
      <> "Wait for each result. On specialist assignments, including follow-ups, "
      <> "use a permitted command tool for the root entry's task check before responding. "
      <> "If a required tool is unavailable, report the gap and stop.\n"
