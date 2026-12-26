"""Synthetic GitHub responses exercise the same read path as a real Story."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

MEMORY = Path(__file__).resolve().parents[3] / ".ai4x"
sys.path.insert(0, str(MEMORY / "utl"))
import check_ready as ready

BOARD = dict(id="P1", owner=dict(login="normenmueller"), number=3)
ADDED = dict(__typename="AddedToProjectV2Event", id="add", project=dict(id="P1"),
             createdAt="2026-12-01T10:00:00Z")
MOVE = dict(__typename="ProjectV2ItemStatusChangedEvent", id="event", project=dict(id="P1"),
            actor=dict(__typename="User", login="normenmueller"), wasAutomated=False,
            previousStatus="Refinement", status="Ready", createdAt="2026-12-01T10:10:00Z")
ITEM = dict(id="item", createdAt=ADDED["createdAt"], isArchived=False, project=BOARD,
            fieldValueByName=dict(name="Ready"))


def page(events=(ADDED, MOVE), cursor=None, item=ITEM, **changes):
    issue = dict(id="issue", number=256, state="OPEN",
                 labels=dict(nodes=[dict(name="level:story")], pageInfo=dict(hasNextPage=False)),
                 projectItems=dict(nodes=[item], pageInfo=dict(hasNextPage=False)),
                 timelineItems=dict(nodes=list(events), pageInfo=dict(hasPreviousPage=cursor is not None,
                                                                    startCursor=cursor)))
    issue.update(changes)
    return dict(data=dict(viewer=dict(login="gertrud-ai4x"),
                          repository=dict(nameWithOwner="normenmueller/ai4X", issue=issue)))


class ReadyTests(unittest.TestCase):
    def run_check(self, *pages, number="256"):
        output = io.StringIO()
        responses = [p if isinstance(p, BaseException) else subprocess.CompletedProcess(
            [], 0, json.dumps(p).encode() if isinstance(p, dict) else p, b"private-error") for p in pages]
        with patch.dict(os.environ, GH_TOKEN="private-token", GITHUB_TOKEN="private-token",
                        GH_HOST="elsewhere"), patch.object(subprocess, "run", side_effect=responses) as run:
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                code = ready.main([number])
        for args, kwargs in run.call_args_list:
            self.assertEqual(args[0], ["gh-gertrud", "api", "graphql", "--input", "-"])
            self.assertTrue(json.loads(kwargs["input"])["query"].strip().startswith("query"))
            self.assertFalse({"GH_TOKEN", "GITHUB_TOKEN", "GH_HOST"} & kwargs["env"].keys())
        self.assertNotIn("private-", output.getvalue())
        return code, output.getvalue(), run.call_args_list

    def test_only_a_stable_current_membership_supplies_evidence(self):
        older = page([ADDED])
        newer = page([MOVE, dict(MOVE, id="other", project=dict(id="P2"))], "older")
        result = self.run_check(newer, older, newer, older)
        self.assertEqual(result[0], 0, result[1])
        evidence = json.loads(result[1])
        self.assertEqual((evidence["item"], evidence["event"]), ("item", "event"))
        self.assertEqual(evidence["actor"], "normenmueller")
        self.assertIs(evidence["wasAutomated"], False)
        self.assertEqual([json.loads(call.kwargs["input"])["variables"].get("before")
                          for call in result[2]], [None, "older", None, "older"])
        self.assertEqual(self.run_check(newer, older, newer, older)[1], result[1])

    def test_project_automation_can_record_membership_one_second_after_creation(self):
        bot = dict(__typename="Bot", login="github-project-automation", id="bot")
        item = dict(ITEM, creator=bot, createdAt="2026-12-01T09:59:59Z")
        added = dict(ADDED, actor=bot)
        initial = dict(MOVE, id="first", actor=bot, previousStatus="", status="Backlog",
                       createdAt=added["createdAt"])
        refine = dict(MOVE, id="refine", previousStatus="Backlog", status="Refinement",
                      createdAt="2026-12-01T10:05:00Z")

        def history(member=item, start=added, first=initial):
            return page([start, first, refine, MOVE], item=member)

        normal = history()
        code, output, _ = self.run_check(normal, normal)
        self.assertEqual(code, 0, output)
        self.assertEqual(json.loads(output)["event"], MOVE["id"])
        newer = page([initial, refine, MOVE], "older", item=item)
        older = page([added], item=item)
        self.assertEqual(self.run_check(newer, older, newer, older)[0], 0)

        other = dict(bot, id="another")
        for bad in (history(member=dict(item, createdAt="2026-12-01T09:59:58Z")),
                    history(member=dict(item, createdAt="2026-12-01T10:00:01Z")),
                    history(member=dict(item, creator=None)),
                    history(start=dict(added, actor=other)),
                    history(first=dict(initial, actor=other)),
                    history(first=dict(initial, previousStatus="Paused")),
                    page([added, dict(initial, status="Other"), dict(refine, previousStatus="Other"),
                          MOVE], item=item),
                    history(first=dict(initial, createdAt="2026-12-01T10:00:01Z")),
                    page([added, refine, MOVE], item=item),
                    page([added, initial, refine, MOVE, dict(added, id="again")], item=item)):
            with self.subTest(bad=bad):
                self.assertEqual(self.run_check(bad, bad)[0], 2)
        collisions = ("issue", "P1", "item", "add", "first", "refine", "event")
        invalid = [dict(bot, __typename="User"), dict(bot, login="some-bot"), dict(bot, id="")]
        for actor in invalid + [dict(bot, id=ref) for ref in collisions]:
            with self.subTest(actor=actor):
                bad = history(dict(item, creator=actor), dict(added, actor=actor), dict(initial, actor=actor))
                self.assertEqual(self.run_check(bad, bad)[0], 2)
        changed = history(first=dict(initial, id="new"))
        self.assertEqual(self.run_check(normal, changed)[0], 2)
        changed = page([added, initial, dict(refine, id="new"), MOVE], item=item)
        self.assertEqual(self.run_check(normal, changed)[0], 2)
        for change in (dict(actor=bot), dict(wasAutomated=True)):
            bad = page([added, initial, refine, dict(MOVE, **change)], item=item)
            self.assertEqual(self.run_check(bad)[0], 1)

    def test_wrong_decision_or_later_move(self):
        for change in (dict(previousStatus="Backlog"), dict(wasAutomated=True),
                       dict(actor=dict(login="gertrud-ai4x", __typename="User")),
                       dict(actor=dict(login="normenmueller", __typename="Bot"))):
            with self.subTest(change=change):
                self.assertEqual(self.run_check(page([ADDED, dict(MOVE, **change)]))[0], 1)
        later = dict(MOVE, id="latest", previousStatus="Ready", status="In progress")
        self.assertEqual(self.run_check(page([ADDED, MOVE, later],
                         item=dict(ITEM, fieldValueByName=dict(name="In progress"))))[0], 1)
        self.assertEqual(self.run_check(page(state="CLOSED"))[0], 1)

    def test_incomplete_or_conflicting_evidence(self):
        removed = dict(ADDED, id="remove", __typename="RemovedFromProjectV2Event")
        again = dict(ADDED, id="again", createdAt="2026-12-01T10:15:00Z")
        current = dict(ITEM, id="new", createdAt=again["createdAt"])
        for bad in (page([]), page([MOVE]), page([ADDED]), page([ADDED, MOVE, removed]),
                    page([ADDED, MOVE, removed, again], item=current),
                    page([ADDED, dict(MOVE, project=dict(id="P2"))]),
                    page([ADDED, MOVE, MOVE]), page([ADDED, MOVE, None]),
                    page([ADDED, MOVE, dict(MOVE, id="hidden", project=None)]),
                    page([ADDED, dict(MOVE, status="In progress")]),
                    page([ADDED, dict(MOVE, wasAutomated=0)]), page([ADDED, dict(MOVE, id="")]),
                    page([ADDED, dict(MOVE, actor=None)]), page([ADDED, dict(MOVE, previousStatus=[])]),
                    page([ADDED, dict(MOVE, actor={"login": ["x"], "__typename": "User"})]), page([ADDED, dict(MOVE, createdAt="bad")]),
                    page(item=dict(ITEM, isArchived=True)), page(item=dict(ITEM, createdAt=again["createdAt"])),
                    page(item=dict(ITEM, project=dict(BOARD, number=4))), page(number=257),
                    page(labels=dict(nodes=[], pageInfo=dict(hasNextPage=False))),
                    page(projectItems=dict(nodes=[ITEM, ITEM], pageInfo=dict(hasNextPage=False))),
                    page(projectItems=dict(nodes=[ITEM], pageInfo=dict(hasNextPage=True))),
                    dict(page(), errors=[dict(message="private-error")])):
            with self.subTest(bad=bad):
                self.assertEqual(self.run_check(bad)[0], 2)
        fresh = page([ADDED, MOVE, removed, again,
                      dict(MOVE, id="fresh", createdAt="2026-12-01T10:20:00Z")], item=current)
        self.assertEqual(self.run_check(fresh, fresh)[0], 0)

    def test_distinct_references_and_continuous_history_across_pages(self):
        for collision in ("item", "P1", "issue"):
            for events in ([ADDED, dict(MOVE, id=collision)], [dict(ADDED, id=collision), MOVE]):
                bad = page(events)
                self.assertEqual(self.run_check(bad, bad)[0], 2)
        tied = page([ADDED, dict(MOVE, createdAt=ADDED["createdAt"])])
        self.assertEqual(self.run_check(tied, tied)[0], 2)
        newer = page([MOVE], "older")
        previous = dict(MOVE, id="earlier", createdAt="2026-12-01T10:09:00Z",
                        previousStatus="Backlog", status="Refinement")
        older = page([ADDED, previous])
        self.assertEqual(self.run_check(newer, older, newer, older)[0], 0)
        for change in (dict(status="In progress"), dict(previousStatus=None), dict(status=None)):
            bad = page([ADDED, dict(previous, **change)])
            self.assertEqual(self.run_check(newer, bad, newer, bad)[0], 2)

    def test_binding_and_wrong_identity(self):
        for key in ("viewer", "repo", "item", "labels", "archived"):
            bad = page()
            repo = bad["data"]["repository"]
            issue = repo["issue"]
            if key == "viewer":
                bad["data"]["viewer"]["login"] = "other"
            elif key == "repo":
                repo["nameWithOwner"] = "other/ai4X"
            elif key == "item":
                issue["projectItems"]["nodes"] = []
            elif key == "labels":
                issue["labels"]["pageInfo"]["hasNextPage"] = True
            else:
                issue["projectItems"]["nodes"] = [dict(ITEM, isArchived=True)]
            with self.subTest(key=key):
                self.assertEqual(self.run_check(bad)[0], 2)

    def test_bad_policy_stops_before_provider_access(self):
        load = ready.policy.load
        for change in (dict(to="Unrecognized"), dict(manual=False), dict(actor="primary agent")):
            def modified(path):
                data = load(path)
                if path.name == "work-authority.json":
                    next(m for m in data["transitions"] if m["to"] == "Ready").update(change)
                return data

            with patch.object(ready.policy, "load", modified):
                code, _, calls = self.run_check()
                self.assertEqual((code, len(calls)), (2, 0))

    def test_inconsistent_reads(self):
        for new in (page(item=dict(ITEM, id="other")), page([ADDED, dict(MOVE, id="other")]),
                    page(id="other"), page(state="CLOSED")):
            self.assertNotEqual(self.run_check(page(), new)[0], 0)
        self.assertEqual(self.run_check(page([MOVE], "loop"), page([dict(MOVE, id="x")], "loop"))[0], 2)
        self.assertEqual(self.run_check(page([MOVE], ""))[0], 2)
        self.assertEqual(self.run_check(page([MOVE], "more"), page([ADDED], id="changed"))[0], 2)
        same_time = dict(MOVE, id="older", status="Refinement")
        self.assertEqual(self.run_check(page([ADDED, same_time, MOVE]))[0], 2)

    def test_no_raw_errors_or_offline_approval(self):
        for raw in (b'{"private-key":1,"private-key":2}', b'private-token', b'{"id":"event"}',
                    subprocess.TimeoutExpired("private-command", 30), OSError("private-error")):
            self.assertEqual(self.run_check(raw)[0], 2)
        for number in ("-1", "0", "1.5", "1e2", " 256", "abc"):
            code, _, calls = self.run_check(number=number)
            self.assertEqual((code, len(calls)), (2, 0))


if __name__ == "__main__":
    unittest.main()
