{-# LANGUAGE OverloadedStrings #-}

module AI4X.Project.Internal.Adapter.Copilot (assets, render) where

import AI4X.Project.Internal.Host (Adapter)
import Data.ByteString.Char8 (ByteString, pack)
import Data.List.NonEmpty (NonEmpty (..))

tasks :: [String]
tasks = ["ai-suitability", "capability-assessment", "design", "implementation",
         "independent-review", "refinement", "test-cases"]

assets :: [FilePath]
assets = [".github/hooks/delegate.json", ".github/hooks/delegate.py", ".github/agents/ai4x-worker.agent.md"]
  <> [".github/agents/ai4x-" <> task <> ".agent.md" | task <- tasks]

-- | Copilot CLI already includes the root entry in the same request.
-- Repeating the guidance or importing AGENTS.md would send it twice.
render :: [(FilePath, ByteString)] -> Adapter
render static _ = (".github/copilot-instructions.md", body) :| static
  where
    body = "# Copilot CLI entry\n\n"
      <> "The root `AGENTS.md` is the instruction block headed `# Project entry`, even without a file label. "
      <> "If that block is missing, report the gap and stop without a tool call.\n\n"
      <> "For greetings, status and explicit resumption use only the root entry's command without arguments. "
      <> "Wait for its result. Never read startup files separately. "
      <> "For other new tasks, including routine corrections, follow Assignments.\n\n"
      <> "When delegating, wait for the assignment's own successful task check. "
      <> "Pair each fresh task check with one synchronous `task`. "
      <> "Always set `agent_type` to `ai4x-worker` and `mode` to `sync`. "
      <> "Never copy a receiver from a previous call. "
      <> "Wait for the worker before checking the next assignment.\n\n"
      <> "Use exactly one of these lines as the first line of the prompt. "
      <> "Its second word must equal the current `result.task`.\n\n```\n"
      <> pack (unlines ["ai4x " <> task | task <- tasks])
      <> "```\n\nPut the complete brief and evidence immediately after a real newline. "
      <> "For review, line 1 is `ai4x independent-review` and line 2 is `Original requirements`. "
      <> "Follow the profile layout exactly. Put only its JSON object on line 3. "
      <> "Copy the requested signature verbatim from the original request into `required_signature`. "
      <> "Check the decoded value character for character. Use JSON null only if no signature was requested. "
      <> "For a design handoff include the agreed contract, exact signature and "
      <> "constraints. Keep original review criteria and subject intact. Write a fresh prompt for every call. "
      <> "Do not summarize the task check. "
      <> "The hook routes the call and sends instructions directly to the child. Never transcribe them "
      <> "or imitate a previous expanded call. Stop on failure.\n\n"
      <> "Credit actual contributions by role, including your own. Use completed calls as evidence. "
      <> "Never infer authorship from the requester or invent names. If blocked, withhold the draft and any verdict. "
      <> "Report only the requirement, observed evidence and open work.\n\n"
      <> "On specialist assignments, including follow-ups and read-only answers, "
      <> "the primary agent must use a permitted command tool for a fresh task check even if the role is unchanged. "
      <> "If a required tool is unavailable, report the gap and stop.\n"
