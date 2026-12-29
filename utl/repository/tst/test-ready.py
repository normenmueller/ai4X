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

# The continuity suite exercises the Git checkout. Keep these provider tests offline.
BINDING = ready.verified_binding(MEMORY.parent, mode="static")

BOT = dict(__typename="Bot", login="github-project-automation", id="bot")
BOARD = dict(id="P1", owner=dict(login="normenmueller"), number=3)
ADDED = dict(__typename="AddedToProjectV2Event", id="add", actor=BOT, project=dict(id="P1"),
             createdAt="2026-12-01T10:00:00Z")
MOVE = dict(__typename="ProjectV2ItemStatusChangedEvent", id="event", project=dict(id="P1"),
            actor=dict(__typename="User", login="normenmueller", id="ownerUser"), wasAutomated=False,
            previousStatus="Refinement", status="Ready", createdAt="2026-12-01T10:10:00Z")
ITEM = dict(id="item", creator=BOT, createdAt=ADDED["createdAt"], isArchived=False, project=BOARD,
            fieldValueByName=dict(name="Ready"))


SUMMARY = "## PO TL;DR\n\nYou can prioritize ideas without reading the technical details.\n\n## Scope\nprivate-context"
RENDERED = '<h2 dir="auto">PO TL;DR</h2><p>You can prioritize ideas.</p><h2>Scope</h2>'
AGENT = dict(__typename="User", login="gertrud-ai4x", id="agentUser")
JOINED = dict(ADDED, createdAt="2026-12-27T10:00:00Z")
INBOX = dict(MOVE, id="inbox", actor=BOT, previousStatus="", status="Inbox", createdAt=JOINED["createdAt"])
ADMIT = dict(MOVE, id="admit", previousStatus="Inbox", status="Backlog", createdAt="2026-12-27T10:05:00Z")
REFINE = dict(MOVE, id="refine", previousStatus="Backlog", status="Refinement", createdAt="2026-12-27T10:06:00Z")
READY = dict(MOVE, createdAt="2026-12-27T10:08:00Z")
DELAYED = dict(ITEM, createdAt="2026-12-27T09:59:59Z")
BACKLOG = dict(DELAYED, fieldValueByName=dict(name="Backlog"))

# Issue #221 predates the Inbox rule. Gertrud added it, the project bot set the
# initial status, and only the later manual move by the PO admitted it.
USER_ITEM = dict(BACKLOG, creator=AGENT, createdAt="2026-12-01T09:59:58Z")
USER_ADD = dict(ADDED, actor=AGENT)
INITIAL = dict(INBOX, id="initial", status="Backlog", createdAt="2026-12-01T10:00:01Z")
TRIAGE = dict(INBOX, previousStatus="Backlog", actor=AGENT)


def page(events=(ADDED, MOVE), cursor=None, item=ITEM, **changes):
    issue = dict(id="issue", number=256, state="OPEN",
                 labels=dict(nodes=[dict(name="level:story")], pageInfo=dict(hasNextPage=False)),
                 projectItems=dict(nodes=[item], pageInfo=dict(hasNextPage=False)),
                 timelineItems=dict(nodes=list(events), pageInfo=dict(hasPreviousPage=cursor is not None,
                                                                    startCursor=cursor)))
    issue["bodyHTML"] = RENDERED
    issue.update(changes)
    return dict(data=dict(viewer=dict(login="gertrud-ai4x"),
                          repository=dict(nameWithOwner="normenmueller/ai4X", issue=issue)))


class ReadyTests(unittest.TestCase):
    def setUp(self):
        binding = patch.object(ready, "verified_binding", return_value=BINDING)
        binding.start()
        self.addCleanup(binding.stop)

    def run_check(self, *pages, number="256", admission=False):
        output = io.StringIO()
        responses = [p if isinstance(p, BaseException) else subprocess.CompletedProcess(
            [], 0, json.dumps(p).encode() if isinstance(p, dict) else p, b"private-error") for p in pages]
        with patch.dict(os.environ, GH_TOKEN="private-token", GITHUB_TOKEN="private-token",
                        GH_HOST="elsewhere"), patch.object(subprocess, "run", side_effect=responses) as run:
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                code = ready.main(["--admission", number] if admission else [number])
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

    def test_bot_can_record_inbox_after_adding_the_item(self):
        # #302: creation, addition and Inbox were three successive seconds.
        for created, entered in (("09:59:59", "10:00:01"), ("09:59:52", "10:00:04")):
            item = dict(BACKLOG, createdAt=f"2026-12-27T{created}Z")
            first = dict(INBOX, createdAt=f"2026-12-27T{entered}Z")
            with self.subTest(created=created, entered=entered):
                older = page([JOINED], item=item, body=SUMMARY)
                newer = page([first, ADMIT], "older", item=item, body=SUMMARY)
                code, out, _ = self.run_check(newer, older, newer, older, admission=True)
                self.assertEqual(code, 0, out)
                evidence = json.loads(out)
                self.assertEqual((evidence["membership"], evidence["admission"]), ("add", "admit"))
                self.assertEqual(self.run_check(newer, older)[0], 1)
                story = page([JOINED, first, ADMIT, REFINE, READY],
                             item=dict(item, fieldValueByName=dict(name="Ready")), body=SUMMARY)
                code, out, _ = self.run_check(story, story)
                self.assertEqual(code, 0, out)
                self.assertEqual(json.loads(out)["event"], READY["id"])

    def test_late_bot_inbox_still_requires_unambiguous_history_and_personal_admission(self):
        first = dict(INBOX, createdAt="2026-12-27T10:00:01Z")

        def history(*events):
            return page([JOINED, *events], item=BACKLOG, body=SUMMARY)

        for bad in (history(dict(first, actor=dict(BOT, id="other")), ADMIT),
                    history(dict(first, actor=AGENT), ADMIT),
                    history(dict(first, createdAt=ADMIT["createdAt"]), ADMIT),
                    history(dict(JOINED, id="duplicate"), first, ADMIT),
                    history(dict(JOINED, id="removed", __typename="RemovedFromProjectV2Event"), first, ADMIT)):
            with self.subTest(bad=bad):
                self.assertEqual(self.run_check(bad, bad, admission=True)[0], 2)
        changed = history(dict(first, id="replacement"), ADMIT)
        self.assertEqual(self.run_check(history(first, ADMIT), changed, admission=True)[0], 2)
        for change in (dict(actor=BOT), dict(actor=AGENT), dict(wasAutomated=True)):
            bad = history(first, dict(ADMIT, **change))
            self.assertEqual(self.run_check(bad, bad, admission=True)[0], 1)

    def test_same_second_does_not_override_missing_or_conflicting_creator(self):
        item = dict(USER_ITEM, createdAt=USER_ADD["createdAt"])
        for creator in (None, dict(AGENT, id="other"), BOT):
            case = page([USER_ADD, INITIAL, TRIAGE, ADMIT], item=dict(item, creator=creator), body=SUMMARY)
            code, out, _ = self.run_check(case, case, admission=True)
            self.assertEqual(code, 2)
            self.assertIn("membership creator", out)

    def test_user_membership_and_personal_admission_are_separate(self):
        for number, item, first in (
                (221, USER_ITEM, INITIAL),
                (256, dict(USER_ITEM, createdAt="2026-12-01T09:59:52Z"),
                 dict(INITIAL, createdAt="2026-12-01T10:00:04Z"))):
            with self.subTest(number=number):
                older = page([USER_ADD], item=item, number=number, body=SUMMARY)
                newer = page([first, TRIAGE, ADMIT], "older", item=item, number=number, body=SUMMARY)
                code, out, _ = self.run_check(newer, older, newer, older, number=str(number), admission=True)
                self.assertEqual(code, 0, out)
                evidence = json.loads(out)
                self.assertEqual((evidence["membership"], evidence["event"], evidence["actor"]),
                                 (USER_ADD["id"], ADMIT["id"], MOVE["actor"]["login"]))

    def test_user_membership_still_requires_both_personal_decisions_for_ready(self):
        def story(admit=ADMIT, start=READY):
            events = [USER_ADD, INITIAL, TRIAGE, admit, dict(REFINE, actor=AGENT), start]
            return page(events, item=dict(USER_ITEM, fieldValueByName=dict(name="Ready")), body=SUMMARY)

        valid = story()
        code, out, _ = self.run_check(valid, valid)
        self.assertEqual(code, 0, out)
        evidence = json.loads(out)
        self.assertEqual((evidence["admission"], evidence["event"]), (ADMIT["id"], READY["id"]))
        for change in (dict(actor=AGENT), dict(actor=BOT), dict(wasAutomated=True)):
            for bad in (story(admit=dict(ADMIT, **change)), story(start=dict(READY, **change))):
                self.assertNotEqual(self.run_check(bad, bad)[0], 0)

    def test_delayed_user_membership_requires_stable_creator_and_automation(self):
        def history(creator=AGENT, actor=AGENT, bot=BOT):
            return page([dict(USER_ADD, actor=actor), dict(INITIAL, actor=bot), dict(TRIAGE, actor=actor), ADMIT],
                        item=dict(USER_ITEM, creator=creator), body=SUMMARY)

        changed = dict(AGENT, id="otherUser")
        missing = dict(AGENT, id=None)
        for bad in (history(creator=None), history(creator=missing, actor=missing),
                    history(creator=changed), history(actor=changed), history(actor=dict(AGENT, login="other")),
                    history(bot=AGENT), history(bot=dict(BOT, id="")), history(bot=dict(BOT, login="other"))):
            with self.subTest(bad=bad):
                self.assertEqual(self.run_check(bad, bad, admission=True)[0], 2)
        for updated in (history(changed, changed), history(bot=dict(BOT, id="anotherBot"))):
            code, out, _ = self.run_check(history(), updated, admission=True)
            self.assertEqual(code, 2)
            self.assertIn("changed on recheck", out)

    def test_delayed_membership_rejects_conflicts_before_the_add_even_across_pages(self):
        events = [USER_ADD, INITIAL, TRIAGE, ADMIT]
        for kind in ("AddedToProjectV2Event", "RemovedFromProjectV2Event"):
            conflict = dict(USER_ADD, __typename=kind, id="other", createdAt="2026-12-01T09:59:59Z")
            for pages in ((page([conflict, *events], item=USER_ITEM, body=SUMMARY),),
                          (page(events, "older", item=USER_ITEM, body=SUMMARY),
                           page([conflict], item=USER_ITEM, body=SUMMARY))):
                with self.subTest(kind=kind, pages=len(pages)):
                    self.assertEqual(self.run_check(*pages, *pages, admission=True)[0], 2)

    def test_conflicting_account_ids_cannot_establish_a_personal_decision(self):
        for actor in (dict(MOVE["actor"], id=AGENT["id"]), dict(MOVE["actor"], id=BOT["id"]),
                      dict(MOVE["actor"], id=USER_ADD["id"]), dict(MOVE["actor"], id="")):
            case = page([USER_ADD, INITIAL, TRIAGE, dict(ADMIT, actor=actor)], item=USER_ITEM, body=SUMMARY)
            with self.subTest(actor=actor):
                code, out, _ = self.run_check(case, case, admission=True)
                self.assertEqual(code, 2)
                self.assertIn("actor", out)
        other = dict(READY, actor=dict(MOVE["actor"], id="differentOwner"))
        case = page([USER_ADD, INITIAL, TRIAGE, ADMIT, dict(REFINE, actor=AGENT), other],
                    item=dict(USER_ITEM, fieldValueByName=dict(name="Ready")), body=SUMMARY)
        code, out, _ = self.run_check(case, case)
        self.assertEqual(code, 2)
        self.assertIn("actor", out)

    def test_an_older_event_cannot_hide_a_conflicting_add(self):
        conflict = dict(USER_ADD, id="other", createdAt="2026-12-01T09:59:59Z")
        prior = dict(USER_ADD, id="prior", createdAt="2026-12-01T09:59:57Z")
        current = [prior, USER_ADD, INITIAL, TRIAGE, ADMIT]
        for pages in ((page([conflict, *current], item=USER_ITEM, body=SUMMARY),),
                      (page(current, "older", item=USER_ITEM, body=SUMMARY),
                       page([conflict], item=USER_ITEM, body=SUMMARY))):
            with self.subTest(pages=len(pages)):
                code, out, _ = self.run_check(*pages, *pages, admission=True)
                self.assertEqual(code, 2)
                self.assertIn("unordered history", out)

    def test_only_admission_after_rejoining_counts(self):
        prior = [dict(USER_ADD, id="old-add", createdAt="2026-11-30T10:00:00Z"),
                 dict(INITIAL, id="old-initial", status="Inbox", createdAt="2026-11-30T10:00:01Z"),
                 dict(ADMIT, id="old-admission", createdAt="2026-11-30T10:05:00Z"),
                 dict(ADDED, __typename="RemovedFromProjectV2Event", id="removed", createdAt="2026-11-30T10:10:00Z")]
        older = page(prior, item=USER_ITEM, body=SUMMARY)
        stale = page([USER_ADD, INITIAL], "older", item=USER_ITEM, body=SUMMARY)
        self.assertNotEqual(self.run_check(stale, older, stale, older, admission=True)[0], 0)
        fresh = page([USER_ADD, INITIAL, TRIAGE, ADMIT], "older", item=USER_ITEM, body=SUMMARY)
        code, out, _ = self.run_check(fresh, older, fresh, older, admission=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(json.loads(out)["event"], ADMIT["id"])

    def test_admission_any_issue_with_verified_summary_and_delayed_inbox(self):
        admitted = page([JOINED, INBOX, ADMIT], item=BACKLOG, body=SUMMARY,
                        labels=dict(nodes=[], pageInfo=dict(hasNextPage=False)))
        for _ in range(2):
            code, out, _ = self.run_check(admitted, admitted, admission=True)
            self.assertEqual(code, 0, out)
            self.assertEqual(json.loads(out)["event"], "admit")
        self.assertNotEqual(self.run_check(admitted)[0], 0)  # No Story start.
        for change in (dict(actor=BOT), dict(actor=AGENT), dict(wasAutomated=True),
                       dict(previousStatus=""), dict(previousStatus="Refinement")):
            bad = page([JOINED, INBOX, dict(ADMIT, **change)], item=BACKLOG, body=SUMMARY)
            with self.subTest(change=change):
                self.assertEqual(self.run_check(bad, admission=True)[0], 1)
        delegated = page([JOINED, INBOX, ADMIT], item=BACKLOG, body=SUMMARY)
        delegated["data"]["viewer"]["login"] = "normenmueller"
        self.assertEqual(self.run_check(delegated, admission=True)[0], 2)
        for body, html in [
            ("", ""), ("## PO TL;DR", "<h2>PO TL;DR</h2>"),
            ("## PO TL;DR\n\n<!-- comment -->\n## Scope\nDetails", "<h2>PO TL;DR</h2><h2>Scope</h2>Details"),
            ("Intro\n" + SUMMARY, "<p>Intro</p>" + RENDERED), ("## Scope\nA proposal", "<h2>Scope</h2>A proposal"),
            (SUMMARY + "\n## PO TL;DR\nAgain", RENDERED + "<h2>PO TL;DR</h2>Again"),
            (SUMMARY + "\n\nPO TL;DR\n--------", RENDERED + "<h2>PO TL;DR</h2>"),
        ]:
            bad = page([JOINED, INBOX, ADMIT], item=BACKLOG, body=body, bodyHTML=html)
            self.assertEqual(self.run_check(bad, admission=True)[0], 1)
        example = page([JOINED, INBOX, ADMIT], item=BACKLOG, body=SUMMARY + "\n```\n## PO TL;DR\n```",
                       bodyHTML=RENDERED + "<pre><code>## PO TL;DR</code></pre>")
        self.assertEqual(self.run_check(example, example, admission=True)[0], 0)
        changed = page([JOINED, INBOX, ADMIT], item=BACKLOG, body=SUMMARY + " revised")
        self.assertEqual(self.run_check(admitted, changed, admission=True)[0], 2)

    def test_ready_checks_the_latest_admission_and_personal_start_separately(self):
        def story(*events, body=SUMMARY):
            return page([JOINED, INBOX, *events], item=DELAYED, body=body)

        valid = story(ADMIT, REFINE, READY)
        self.assertEqual(self.run_check(valid, valid)[0], 0)
        returned = dict(INBOX, previousStatus="Backlog", id="returned", createdAt="2026-12-27T10:05:10Z")
        invalid = dict(ADMIT, id="other", actor=AGENT, createdAt="2026-12-27T10:05:20Z")
        for bad in (story(ADMIT, REFINE, READY, body=""),
                    story(dict(REFINE, previousStatus="Inbox"), READY),
                    story(dict(ADMIT, actor=BOT), REFINE, READY),
                    story(dict(ADMIT, wasAutomated=True), REFINE, READY),
                    story(ADMIT, returned, invalid, REFINE, READY),
                    story(ADMIT, REFINE, dict(READY, actor=AGENT)),
                    story(ADMIT, REFINE, dict(READY, wasAutomated=True))):
            self.assertEqual(self.run_check(bad, bad)[0], 1)
        # A misrouted new item cannot claim the legacy Backlog exception.
        direct = page([JOINED, dict(INBOX, status="Backlog"), REFINE, READY], item=DELAYED, body=SUMMARY)
        self.assertEqual(self.run_check(direct, direct)[0], 2)
        bad_bot = page([JOINED, dict(INBOX, actor=AGENT), ADMIT, REFINE, READY], item=DELAYED, body=SUMMARY)
        self.assertEqual(self.run_check(bad_bot, bad_bot)[0], 2)

    def test_reopening_does_not_restore_decisions(self):
        reopened = dict(__typename="ReopenedEvent", id="reopen", createdAt="2026-12-27T11:00:00Z")
        events = [JOINED, INBOX, ADMIT]
        bad = page(events + [reopened], item=BACKLOG, body=SUMMARY)
        self.assertEqual(self.run_check(bad, admission=True)[0], 2)
        stale = page(events + [REFINE, READY, reopened], item=DELAYED, body=SUMMARY)
        self.assertEqual(self.run_check(stale)[0], 2)
        closed = dict(__typename="ClosedEvent", id="close", createdAt="2026-12-27T10:20:00Z",
                      stateReason="NOT_PLANNED")
        fresh = page([JOINED, INBOX, closed, reopened, dict(ADMIT, createdAt="2026-12-27T12:00:00Z")],
                     item=BACKLOG, body=SUMMARY)
        self.assertEqual(self.run_check(fresh, fresh, admission=True)[0], 0)

        # A later Ready move cannot revive admission to a rejected Issue.
        again = dict(REFINE, createdAt="2026-12-27T12:10:00Z")
        latest = dict(READY, createdAt="2026-12-27T12:15:00Z")
        for prior in ([closed, reopened], [reopened], [dict(closed, stateReason=None), reopened]):
            inconsistent = page(events + prior + [again, latest], item=DELAYED, body=SUMMARY)
            self.assertEqual(self.run_check(inconsistent, inconsistent)[0], 2)
        delivered = page(events + [dict(closed, stateReason="COMPLETED"), reopened, again, latest],
                         item=DELAYED, body=SUMMARY)
        self.assertEqual(self.run_check(delivered, delivered)[0], 0)

    def test_initial_status_can_precede_add_only_in_the_same_second(self):
        previous = page([INBOX], item=BACKLOG, body=SUMMARY)
        current = page([JOINED, ADMIT], "before", item=BACKLOG, body=SUMMARY)
        code, out, _ = self.run_check(current, previous, current, previous, admission=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(json.loads(out)["membership"], "add")
        for change in (dict(status="Backlog"), dict(previousStatus="Paused"),
                       dict(createdAt="2026-12-27T09:59:58Z"), dict(createdAt="2026-12-27T10:00:01Z")):
            wrong = page([dict(INBOX, **change)], item=BACKLOG, body=SUMMARY)
            self.assertEqual(self.run_check(current, wrong, admission=True)[0], 2)
        missing = page([JOINED, ADMIT], item=dict(BACKLOG, createdAt=JOINED["createdAt"]), body=SUMMARY)
        self.assertEqual(self.run_check(missing, missing, admission=True)[0], 2)
        bad = page([JOINED, INBOX, ADMIT, REFINE, READY],
                   item=dict(DELAYED, createdAt="2026-12-28T10:00:00Z"), body=SUMMARY)
        self.assertEqual(self.run_check(bad, bad)[0], 2)

    def test_only_confirmed_migrations_bridge_a_cleared_status(self):
        initial = dict(INBOX, id="initial", status="Backlog", createdAt=ADDED["createdAt"])
        restored = dict(INBOX, actor=AGENT)
        for row in ready.configuration()[1]["inbox_migration"]:
            clear = dict(MOVE, id=row["cleared"], previousStatus="Backlog", status="")
            member = dict(ITEM, id=row["item"])

            def run(cleared=clear, restore=restored, item=member, issue=row["issue"], number=row["number"],
                    admission=True):
                events = [ADDED, initial, cleared, restore, ADMIT]
                if admission:
                    item = dict(item, fieldValueByName=dict(name="Backlog"))
                else:
                    events.extend([REFINE, READY])
                case = page(events, item=item, number=number, id=issue, body=SUMMARY)
                return self.run_check(case, case, number=str(number), admission=admission)[0]

            with self.subTest(row=row):
                self.assertEqual(run(), 0)
                self.assertEqual(run(admission=False), 0)
                self.assertNotEqual(run(item=dict(member, id="changed")), 0)
                self.assertNotEqual(run(issue="changed"), 0)
                self.assertNotEqual(run(number=99), 0)
                self.assertNotEqual(run(cleared=dict(clear, id="other")), 0)
                self.assertNotEqual(run(cleared=dict(clear, actor=AGENT)), 0)
                self.assertNotEqual(run(restore=dict(restored, actor=BOT)), 0)
                missing = page([ADDED, restored, ADMIT, REFINE, READY], id=row["issue"],
                               item=member, number=row["number"], body=SUMMARY)
                self.assertEqual(self.run_check(missing, missing, number=str(row["number"]))[0], 2)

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

    def test_bad_route_stops_before_provider_access(self):
        with patch.object(ready, "verified_binding", side_effect=ValueError("ambiguous handoff")), \
                patch.object(ready, "lookup") as provider, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(ready.main(["256"]), 2)
            provider.assert_not_called()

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
