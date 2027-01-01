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
      <> "For fresh tasks read the startup files in the listed order. Wait for each result.\n\n"
      <> "On every assignment, including follow-ups after a status reply, make file tool calls "
      <> "for the root entry's Assignments steps before giving an answer. "
      <> "Use `view` or another permitted project file reader. "
      <> "If no reader is available, report the gap and stop.\n"
