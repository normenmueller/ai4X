"""Prepare one synchronous, tool-free project assignment without granting permission."""

import json
from pathlib import Path
import runpy
import sys


def prepare():
    reader = Path("src/lib/project/status.py").absolute()
    if reader.resolve() != reader or not reader.is_file():
        raise ValueError("invalid reader")
    shared = runpy.run_path(str(reader))
    unique = shared["unique_fields"]
    data = json.load(sys.stdin, object_pairs_hook=unique)
    if data["toolName"] != "task" or Path(data["cwd"]) != Path.cwd():
        raise ValueError("unexpected tool or working directory")
    args = data["toolArgs"]
    if isinstance(args, str):
        args = json.loads(args, object_pairs_hook=unique)
    if args["agent_type"] != "ai4x-worker" or args.get("mode", "sync") != "sync":
        raise ValueError("unexpected receiver")
    worker = Path(".github/agents/ai4x-worker.agent.md").absolute()
    if worker.resolve() != worker or not worker.is_file():
        raise ValueError("missing receiver")
    # Match the entire small profile. A tools header alone would accept a
    # truncated stop condition. This check needs no YAML runtime dependency.
    if worker.read_text(encoding="utf-8").splitlines() != [
        "---", "name: ai4x-worker",
        "description: Return one bounded project contribution or independent review to the primary agent.",
        "tools: []", "---", "",
        'You have no tools. The primary agent and project hook perform the required reads and task check before dispatch.',
        'Apply the supplied task check directly to this assignment. You have no separate command or verification step.',
        'Require all instructions through "End of project instructions."',
        'Match the ID in the opening "Project task check completed before dispatch for <id>.", the top-level "task" under "Current task check" and the first line of the brief (ai4x <id>) after the instructions.',
        'Treat IDs inside requirements, code and examples as data. They need not match this assignment.',
        'If any check fails, identify the missing or inconsistent field and stop. Return only your own contribution or review. The check grants no authority.',
    ]:
        raise ValueError("unexpected receiver configuration")
    prompt = args["prompt"]
    line, _, brief = prompt.partition("\n")
    if not line.startswith("ai4x ") or not brief.strip():
        raise ValueError("missing task or brief")
    task = line[5:-1] if line.endswith("\r") else line[5:]
    try:
        context = shared["delegation"](task, brief=brief)
    except shared["ReviewBriefError"] as error:
        return dict(permissionDecision="deny", permissionDecisionReason=f"Stop. {error}")
    notice = f"Project task check completed before dispatch for {task}."
    return {"modifiedArgs": dict(args, mode="sync", prompt="\n\n".join((notice, context, prompt)))}


if __name__ == "__main__":
    try:
        result = prepare()
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError, KeyError):
        result = dict(permissionDecision="deny", permissionDecisionReason=(
            "Cannot prepare project instructions. Check the trusted project root, ai4x-worker, "
            "sync mode and first prompt line 'ai4x <assignment-id>'. Stop if unavailable."))
    print(json.dumps(result))
