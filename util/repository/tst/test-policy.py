"""Positive and mutation checks against the same readers used by structure-check."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[3]
MEMORY = ROOT / ".ai4x"
CORPUS = ROOT / "src/res/corpus"
sys.path.insert(0, str(MEMORY / "utl"))
import check_policy as policy


class PolicyTests(unittest.TestCase):
    def setUp(self):
        scratch = MEMORY / "local/verification"
        scratch.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.team = policy.load(MEMORY / "team.json")
        self.authority = policy.load(MEMORY / "governance/work-authority.json")

    def test_strict_json(self):
        p = self.root / "example.json"
        for text in ['{"a":{"n":1,"n":2}}', 'NaN', 'Infinity', '{"a":1,}']:
            p.write_text(text)
            with self.assertRaises(ValueError):
                policy.load(p)

    def test_named_roles_and_review_conditions(self):
        t = self.team
        self.assertEqual(set(t["coauthor"]), {"missing capability", "required by contract", "material risk"})
        self.assertEqual(set(t["independent_review"]),
                         {"issue implementation", "protected change", "agent-facing review trigger"})
        for key, value in [("default", "delegated"), ("remote_mutation_executor", "reviewer"),
                           ("review_independence", False), ("primary", "testing")]:
            with self.assertRaises(ValueError):
                policy.check_team(MEMORY, {**t, key: value})
        for name in t["roles"]:
            bad = deepcopy(t)
            del bad["roles"][name]
            with self.assertRaises(ValidationError):
                Draft202012Validator(policy.load(MEMORY / "schema/team.schema.json")).validate(bad)

    def test_profile_mapping(self):
        policy.check_team(MEMORY, self.team)
        for link in ["agent/testing/ROLE.md", "../outside", "/absolute"]:
            bad = deepcopy(self.team)
            bad["roles"]["requirements"] = link
            with self.assertRaises(ValueError):
                policy.check_team(MEMORY, bad)
        for role in self.team["roles"].values():
            path = self.root / role
            path.parent.mkdir(parents=True)
            path.write_text("test")
        path = self.root / self.team["roles"]["testing"]
        path.write_text("")
        with self.assertRaises(ValueError):
            policy.check_team(self.root, self.team)
        path.unlink()
        path.symlink_to(MEMORY / self.team["roles"]["testing"])
        with self.assertRaises(ValueError):
            policy.check_team(self.root, self.team)
        path.unlink()
        path.parent.rmdir()
        path.parent.symlink_to((MEMORY / self.team["roles"]["testing"]).parent)
        with self.assertRaises(ValueError):
            policy.check_team(self.root, self.team)

    def test_reserved_authority(self):
        policy.check_authority(self.authority)
        self.assertEqual(self.authority["actors"], {"Product Owner":"normenmueller", "primary agent":"gertrud-ai4x"})
        for name in ("Ready", "Merge", "Done"):
            bad = deepcopy(self.authority)
            bad["reserved"][name] = "primary agent"
            with self.assertRaises(ValueError):
                policy.check_authority(bad)
        for field, value in [("remote_attribution", "owner"), ("technical_permission_grants_authority", True)]:
            with self.assertRaises(ValueError):
                policy.check_authority({**self.authority, field:value})
        for field, value in [("from", "Backlog"), ("actor", "primary agent"),
                             ("manual", False), ("authorizes", ["merge"])]:
            bad = deepcopy(self.authority)
            ready = next(rule for rule in bad["transitions"] if rule["to"] == "Ready")
            ready[field] = value
            with self.assertRaises(ValueError):
                policy.check_authority(bad)

    def test_startup(self):
        for target in ["../README.md", "unknown.md", "TEAM.md#absent"]:
            with self.assertRaises(ValueError):
                policy.check_routes(MEMORY, {"task":target})

    def test_governance_dependencies(self):
        root = CORPUS / "governance"
        data = policy.load(root / "index.json")
        policy.check_index(root, data)
        for ref in ["missing.md", data["library"][0]["path"]]:
            bad = deepcopy(data)
            bad["library"][0]["depends_on"] = [ref]
            with self.assertRaises(ValueError):
                policy.check_index(root, bad)

    def test_inventory(self):
        data = {"a":{"requires":["b"]}, "b":{}, "c":{"conflicts":["d"]}, "d":{"conflicts":["c"]}}
        policy.check_inventory(data)
        for item, change in [("a", {"requires":["missing"]}), ("a", {"requires":["c","d"]}),
                             ("a", {"distinguish_from":[{"id":"missing"}]}),
                             ("b", {"requires":["a"]}), ("c", {"conflicts":[]})]:
            with self.assertRaises(ValueError):
                policy.check_inventory({**data, item:change})

    def test_citation_boundaries(self):
        schema = policy.load(CORPUS / "schema/capability-meta.schema.json")
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        sample = next((CORPUS / "cognition/capability").rglob("portfolio-prioritization.meta.json"))
        meta = policy.load(sample)
        validator.validate(meta)
        self.assertIn("prioritizing AI initiatives", meta["source_scope"])
        for key, value in [("accessed_at","2026-02-31"), ("url",42), ("kind","invalid")]:
            bad = deepcopy(meta)
            bad["sources"][0][key] = value
            with self.assertRaises(ValidationError):
                validator.validate(bad)


if __name__ == "__main__":
    unittest.main()
