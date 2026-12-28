"""Check the effective REUSE assignments of representative code and resource files."""

import json
import subprocess

EXPECTED = {
    ".ai4x/team.json": "CC-BY-4.0",
    ".ai4x/utl/check_policy.py": "Apache-2.0",
    "src/res/corpus/governance/index.json": "CC-BY-4.0",
    "src/lib/core/src/AI4X/Core.hs": "Apache-2.0",
    "src/res/corpus/cognition/agent/advisory/gertrud/ROLE.md": "CC-BY-4.0",
    "src/res/corpus/cognition/capability/README.md": "CC-BY-4.0",
    "src/res/corpus/schema/capability-meta.schema.json": "Apache-2.0",
    "src/res/corpus/governance/quality/testing.md": "CC-BY-4.0",
}

report = json.loads(subprocess.check_output(["reuse", "--no-multiprocessing", "lint", "--json"]))
files = {entry["path"]: entry for entry in report["files"]}
for path, expected in EXPECTED.items():
    if path not in files:
        raise SystemExit(f"{path}: missing from REUSE report")
    actual = {item["value"] for item in files[path]["spdx_expressions"]}
    if actual != {expected}:
        observed = ", ".join(sorted(actual)) or "none"
        raise SystemExit(f"{path}: expected {expected}, found {observed}")
