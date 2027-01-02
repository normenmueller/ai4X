"""Translate native preflight and child-start events. Run from a trusted project root."""

import json
from pathlib import Path
import runpy
import sys


def respond(event):
    reason = "STOP. Project instructions unavailable. Return the gap to the primary agent."
    try:
        data = json.load(sys.stdin)
        if data.get("hook_event_name") != event or Path(data["cwd"]) != Path.cwd():
            raise ValueError("unexpected event or working directory")
        # Check the shipped configuration without requiring a TOML dependency.
        config = Path(".codex/config.toml").absolute()
        if (config.resolve() != config or not config.is_file()
                or config.read_text(encoding="utf-8").splitlines() != ["[agents]", "max_depth = 1"]):
            raise ValueError("unverified delegation limit")
        reader = Path("src/lib/project/status.py").absolute()
        if reader.resolve() != reader or not reader.is_file():
            raise ValueError("invalid reader")
        context = runpy.run_path(str(reader))["delegation"]()
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError, KeyError):
        if event == "PreToolUse":
            return dict(permissionDecision="deny", permissionDecisionReason=reason)
        context = reason
    return dict(additionalContext=context) if event == "SubagentStart" else {}


if __name__ == "__main__":
    event = sys.argv[1]
    result = respond(event)
    print(json.dumps({"hookSpecificOutput": dict(hookEventName=event, **result)} if result else {}))
