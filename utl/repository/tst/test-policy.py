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
        self.assertEqual(set(t["coauthor"]), {
            "missing capability", "required by contract", "material risk",
            "change to a shared interface, responsibilities or failure behavior",
        })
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
            path.write_text("# " + path.parent.name.replace("-", " "))
        policy.check_team(self.root, self.team)
        path = self.root / self.team["roles"]["testing"]
        path.write_text("# Requirements")
        with self.assertRaisesRegex(ValueError, "heading"):
            policy.check_team(self.root, self.team)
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
        self.assertEqual(self.authority["risk"]["Protected"], "explicit PO authority for each protected effect")
        for name in ("Backlog", "Ready", "Merge", "Done"):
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

    def test_backlog_admission_and_inbox_migration(self):
        for key, value in (("actor", "primary agent"), ("manual", False),
                           ("from", "Refinement"), ("authorizes", ["implementation"])):
            bad = deepcopy(self.authority)
            next(m for m in bad["transitions"] if m["to"] == "Backlog")[key] = value
            with self.assertRaises(ValueError):
                policy.check_authority(bad)
        migration = self.authority["inbox_migration"]
        for invalid in (migration[:-1], [dict(migration[0], number=0)] + migration[1:],
                        [dict(migration[0], item=migration[1]["item"])] + migration[1:]):
            with self.assertRaises(ValueError):
                policy.check_authority(dict(self.authority, inbox_migration=invalid))
        with self.assertRaises(ValueError):
            policy.check_authority(dict(self.authority, inbox_required_after="2026-02-30T00:00:00Z"))

    def test_transition_shapes_and_prerequisites(self):
        schema = policy.load(MEMORY / "schema/work-authority.schema.json")
        validator = Draft202012Validator(schema)
        for move in self.authority["transitions"]:
            if "requires" not in move:
                continue
            for condition in move["requires"]:
                bad = deepcopy(self.authority)
                rule = next(m for m in bad["transitions"] if m["to"] == move["to"])
                rule["requires"].remove(condition)
                with self.assertRaises(ValueError):
                    policy.check_authority(bad)
            del rule["requires"]
            rule.update(manual=False, authorizes=["merge"])
            with self.assertRaises(ValidationError):
                validator.validate(bad)
            with self.assertRaises(ValueError):
                policy.check_authority(bad)
        self.authority["actors"]["Product Owner"] = self.authority["actors"]["primary agent"]
        with self.assertRaises(ValueError):
            policy.check_authority(self.authority)

    def test_task_owners(self):
        # Preserve the owners when the review brief changes.
        owners = {task["deliverable"]: task["role"] for task in self.team["assignments"].values()}
        self.assertEqual(owners, {'AI suitability, model and tool limits, fallback': 'ai-strategy',
            'Domain boundaries, architecture decisions': 'architecture',
            'Capability admission proposals, portfolio health and lifecycle': 'capability-governance',
            ('Independent review comparing Original requirements (exact signature if applicable) '
             'with a separate Review subject (exact proposal or revision). Report expected and actual behavior. '
             'Stop without a verdict if evidence is insufficient.'): 'critical-reviewer',
            'Implementation against accepted criteria': 'implementation',
            'Clarify requirements and open decisions, refine Epics and Stories': 'requirements',
            'Test cases, behavior-first verification, regression coverage': 'testing'})
        self.assertEqual(policy.load(MEMORY / "startup.json"), {'architecture': 'context/architecture.md',
            'hybrid data and migration': 'context/hybrid-project-memory.md',
            'domain terms': 'context/domain-language.md',
            'continuation greeting': 'operation/session-continuity.md',
            'work authority': 'governance/work-authority.md',
            'CLI preview for PO testing': 'governance/work-authority.md#hand-off-a-cli-preview-for-po-testing',
            'functional architecture and typed product boundary': 'context/need-to-capability.md',
            'curation algebra': 'context/curation.md'})

    def test_startup(self):
        for target in ["../README.md", "unknown.md", "TEAM.md#absent"]:
            with self.assertRaises(ValueError):
                policy.check_routes(MEMORY, {"task":target})

    def test_governance_dependencies(self):
        root = CORPUS / "governance"
        data = policy.load(root / "index.json")
        policy.check_index(root, data)
        self.assertEqual(data["tasks"]["capability_authoring"], ["capability-authoring-governance.md"])
        self.assertEqual(data["tasks"]["corpus_review"], ["capability-sweep.md"])
        for task in ("engineering", "architecture", "testing", "review", "requirements", "ai_strategy", "typescript"):
            self.assertEqual(data["tasks"][task], ["quality/" + task.replace("_", "-") + ".md"])
        self.assertEqual(data["tasks"]["agent_role_curation"], ["agent-role-naming.md"])
        self.assertEqual(data["tasks"]["rule_conflict"], ["rule-precedence.md"])
        self.assertEqual(data["tasks"]["feature_implementation"],
                         ["quality/engineering.md", "delivery/development-workflow.md", "quality/implementation.md"])
        self.assertEqual(data["tasks"]["conformance"],
                         ["delivery/development-conformance.md", "delivery/development-conformance-template.md"])
        graph = {row["path"]: row["depends_on"] for row in data["library"]}
        self.assertIn("quality/engineering.md", graph["quality/typescript.md"])
        self.assertIn("capability-authoring-governance.md", graph["capability-sweep.md"])
        for ref in ["missing.md", data["library"][0]["path"]]:
            bad = deepcopy(data)
            bad["library"][0]["depends_on"] = [ref]
            with self.assertRaises(ValueError):
                policy.check_index(root, bad)

    def test_index_drift(self):
        index = self.root / "index.md"
        meta = {"x": {"do_not_use_when": [], "distinguish_from": []}}
        paths = {"x": self.root / "x.md"}
        paths["x"].write_text("## Purpose\n\nMeaning\n\n## Trigger\n\nTrigger\n")
        index.write_text("| `x` | [x](x.md) | Meaning | Trigger | `[]` | `[]` | `[]` | `[]` |")
        policy.check_selection_indexes(self.root, {index}, meta, paths)
        original = index.read_text()
        for value in ("Trigger", "Meaning"):
            index.write_text(original.replace(value, "Wrong"))
            with self.assertRaisesRegex(ValueError, "refresh"):
                policy.check_selection_indexes(self.root, {index}, meta, paths)
        index.write_text(original)
        meta["x"]["requires"] = ["y"]
        with self.assertRaises(ValueError):
            policy.check_selection_indexes(self.root, {index}, meta, paths)

    def test_inventory(self):
        data = {"a":{"requires":["b"]}, "b":{}, "c":{"conflicts":["d"]}, "d":{"conflicts":["c"]}}
        policy.check_inventory(data)
        for item, change in [("a", {"requires":["missing"]}), ("a", {"requires":["c","d"]}),
                             ("a", {"distinguish_from":[{"id":"missing"}]}),
                             ("b", {"requires":["a"]}), ("c", {"conflicts":[]})]:
            with self.assertRaises(ValueError):
                policy.check_inventory({**data, item:change})

    def test_citation_boundaries(self):
        schema = policy.load(CORPUS / "schema/capability-source.schema.json")
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        sample = next((CORPUS / "cognition/capability").rglob("portfolio-prioritization.meta.json"))
        meta = policy.load(sample)
        validator.validate(meta)
        policy.check_sources(meta, sample)
        for url in ("https://[broken", "https://:443", "https://valid.local:not-a-port", "https://host:65536"):
            with self.assertRaisesRegex(ValueError, "invalid source URL"):
                policy.check_sources({"sources": [{"url": url}]}, sample)
        self.assertIn("prioritizing AI initiatives", meta["source_scope"])
        for name in ("center-of-excellence-design", "operating-model-design",
                     "adoption-readiness-assessment", "adoption-roadmapping"):
            scoped = next((CORPUS / "cognition/capability").rglob(name + ".meta.json"))
            self.assertIn("AI application", policy.load(scoped)["source_scope"])
        validator.validate({**meta, "migration_note": "Use the revised source."})
        for patch in ({"version": ""}, {"version": "1.0.0-01"}, {"requires": ["a", "a"]},
                      {"sources": []}, {"owner": "example"}):
            with self.assertRaises(ValidationError):
                validator.validate({**meta, **patch})
        with self.assertRaises(ValidationError):
            validator.validate({k:v for k,v in meta.items() if k != "sources"})
        for key, value in [("accessed_at","2026-02-31"), ("url",42), ("url",""), ("kind","invalid")]:
            bad = deepcopy(meta)
            bad["sources"][0][key] = value
            with self.assertRaises(ValidationError):
                validator.validate(bad)


if __name__ == "__main__":
    unittest.main()
