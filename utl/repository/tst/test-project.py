"""Offline checks for project operations. No GitHub writes or credentials."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPOSITORY), str(REPOSITORY / "github")]
import github_binding

# The continuity suite verifies HEAD and the index. Use the candidate data here.
binding = github_binding.verified_binding(REPOSITORY.parents[1], mode="static")
with patch.object(github_binding, "verified_binding", return_value=binding):
    import project as p


def issue(number, status):
    item = dict(id="item", createdAt="2026-10-01T10:00:00Z", project=dict(id="project", number=3, owner=dict(login="normenmueller")),
                isArchived=False, status=dict(name=status) if status else None)
    return dict(number=number, projectItems=dict(pageInfo=dict(hasNextPage=False), nodes=[item]))


def page(total, nodes, cursor=None):
    return dict(issues=dict(totalCount=total, nodes=nodes,
                            pageInfo=dict(hasNextPage=bool(cursor), endCursor=cursor)))


class Audit(unittest.TestCase):
    def test_all_open_issues_across_pages(self):
        pages = [page(3, [issue(1, "Inbox"), issue(2, "Backlog")], "more"),
                 page(3, [issue(3, "Paused")])]
        with patch.object(p, "read", side_effect=pages) as provider:
            self.assertIn("3 open Issues", p.audit())
            self.assertEqual(provider.call_args.kwargs, {"after": "more"})
        self.assertIn("issues(states:OPEN", p.OPEN)
        self.assertNotIn("parent", p.OPEN)

    def test_routing_failures_are_reported_together(self):
        missed = issue(11, "Inbox")
        missed["projectItems"]["nodes"].clear()
        pages = [page(4, [missed, issue(179, None)], "more"), page(4, [issue(262, None), issue(99, "Done")])]
        with patch.object(p, "read", side_effect=pages), self.assertRaises(p.Conflict) as exc:
            p.audit()
        for number in (11, 179, 262, 99):
            self.assertIn(f"#{number}:", str(exc.exception))

    def test_drift_partial_and_duplicate_pages(self):
        item = issue(1, "Ready")
        for pages in ([page(2, [item])], [page(2, [item], "a"), page(1, [item])],
                      [page(2, [item, item])]):
            with patch.object(p, "read", side_effect=pages), self.assertRaises(p.Conflict):
                p.audit()

    def test_automated_backlog_even_with_false_flag(self):
        new = issue(300, "Backlog")
        new["projectItems"]["nodes"][0]["createdAt"] = p.POLICY["inbox_required_after"]
        move = dict(project=dict(id="project"), previousStatus="", status="Backlog", wasAutomated=False,
                    actor={"__typename": "Bot", "login": "github-project-automation"})
        new["move"] = dict(nodes=[move])
        with patch.object(p, "read", return_value=page(1, [new])):
            with self.assertRaisesRegex(p.Conflict, "#300"):
                p.audit()
            move.update(previousStatus="Inbox", actor={"__typename": "User", "login": p.PO})
            self.assertIn("1 open", p.audit())

    def test_untrusted_or_incomplete_item(self):
        for change in ({"isArchived": True}, {"project": dict(number=4, owner={"login": "elsewhere"})}):
            entry = issue(1, "Backlog")
            entry["projectItems"]["nodes"][0].update(change)
            with self.assertRaises(p.Conflict):
                p.membership(entry)


HEAD = "a" * 40


def delivery(status="In review"):
    story = issue(248, status)
    item = story["projectItems"]["nodes"][0]
    item["createdAt"] = "2026-12-15T11:43:53Z"
    actor = {"login": p.PO}
    story.update(id="story", state="CLOSED", stateReason="COMPLETED",
                 labels={"nodes": [{"name": "level:story"}], "pageInfo": {"hasNextPage": False}},
                 closure={"nodes": [{"__typename": "ClosedEvent", "id": "closed", "actor": actor, "stateReason": "COMPLETED",
                                     "closer": {"id": "pull"}, "createdAt": "2026-12-26T22:06:00Z"}]},
                 move={"nodes": [{"id": status, "project": {"id": "project"}, "status": status,
                                  "actor": {"login": p.AGENT}, "createdAt": "2026-12-26T21:59:59Z"}]})
    move = story["move"]["nodes"][0]
    move["previousStatus"] = "In progress"
    if status == "Done":
        move.update(previousStatus="In review", createdAt="2026-12-26T22:06:01Z")
    pr = dict(number=269, id="pull", state="MERGED", mergedBy=actor, baseRefName="trunk", body="Closes #248",
              isCrossRepository=False, lastEditedAt=None, manual=dict(nodes=[], pageInfo=dict(hasNextPage=False)),
              mergedAt="2026-12-26T22:05:58Z", headRefOid=HEAD,
              mergeCommit=dict(oid="b" * 40, parents=dict(totalCount=1), tree=dict(oid="tree")),
              closingIssuesReferences=dict(nodes=[{"id": "story"}]),
              commits=dict(nodes=[dict(commit=dict(oid=HEAD, tree=dict(oid="tree"),
                                                   statusCheckRollup=dict(state="SUCCESS")))]))
    return dict(viewer=dict(login=p.AGENT), repository=dict(nameWithOwner=p.REPO, issue=story, pullRequest=pr))


OPTIONS = dict(viewer=dict(login=p.AGENT), node=dict(id="project", field=dict(
    id="status", options=[dict(name="Inbox", id="inbox"), dict(name="Done", id="done")])))
UPDATED = dict(updateProjectV2ItemFieldValue=dict(projectV2Item=dict(id="item")))


class Delivery(unittest.TestCase):
    def exercise(self, responses, writes=0, apply=True, refused=False):
        with patch.object(p, "graphql", side_effect=responses) as provider:
            if refused:
                with self.assertRaises(p.Conflict):
                    p.complete(248, 269, HEAD, apply)
            else:
                self.assertIn("#248", p.complete(248, 269, HEAD, apply))
        effects = [call for call in provider.call_args_list if call.args[0].strip().startswith("mutation")]
        self.assertEqual(len(effects), writes)
        if writes:
            self.assertEqual(effects[0].kwargs, dict(project="project", item="item", field="status", option="done"))

    def test_scoped_delivery_and_replay(self):
        self.exercise([delivery()], apply=False)
        self.exercise([delivery(), OPTIONS, delivery(), UPDATED, delivery("Done")], 1)
        self.exercise([delivery("Done")])

    def test_done_must_follow_closure_and_match_our_write(self):
        for change in ({"createdAt": "2026-12-26T21:59:59Z"}, {"previousStatus": "Inbox"}):
            early = delivery("Done")
            early["repository"]["issue"]["move"]["nodes"][0].update(change)
            self.exercise([early], refused=True)
            self.exercise([delivery(), OPTIONS, delivery(), UPDATED, early], 1, refused=True)
        for change in ({"actor": {"login": p.PO}}, {"id": "In review"}):
            other = delivery("Done")
            other["repository"]["issue"]["move"]["nodes"][0].update(change)
            self.exercise([delivery(), OPTIONS, delivery(), UPDATED, other], 1, refused=True)

    def test_refuse_before_write(self):
        for target, key, value in [
            ("issue", "stateReason", "NOT_PLANNED"), ("issue", "state", "OPEN"),
            ("pullRequest", "body", "Refs #248"), ("pullRequest", "body", "Closes #2480"),
            ("pullRequest", "baseRefName", "feature"), ("pullRequest", "isCrossRepository", True),
            ("pullRequest", "headRefOid", "c" * 40), ("pullRequest", "mergedBy", {"login": p.AGENT}),
            ("pullRequest", "closingIssuesReferences", {"nodes": []}),
            ("pullRequest", "manual", {"nodes": [{"id": "story"}], "pageInfo": {"hasNextPage": False}}),
            ("pullRequest", "lastEditedAt", "2026-12-27T00:00:00Z"),
            ("issue", "closure", {"nodes": [{"__typename": "ReopenedEvent"}]}),
        ]:
            with self.subTest(field=key):
                data = delivery()
                data["repository"][target][key] = value
                self.exercise([data], refused=True)
        for status in ("Inbox", "Backlog", "Ready", "In progress"):
            self.exercise([delivery(status)], refused=True)

    def test_wrong_closer_or_squash_or_actor(self):
        for path, key, value in [
            (["issue", "closure", "nodes", 0], "closer", {"id": "other"}),
            (["issue", "move", "nodes", 0], "createdAt", "2026-12-26T22:06:01Z"),
            (["pullRequest", "mergeCommit", "parents"], "totalCount", 2),
            (["pullRequest", "mergeCommit", "tree"], "oid", "other"),
            (["pullRequest", "commits", "nodes", 0, "commit", "statusCheckRollup"], "state", "FAILURE"),
        ]:
            with self.subTest(field=key):
                data = delivery()
                node = data["repository"]
                for part in path:
                    node = node[part]
                node[key] = value
                self.exercise([data], refused=True)
        self.exercise([dict(delivery(), viewer={"login": p.PO})], refused=True)

    def test_changed_evidence_timeout_and_unconfirmed_write(self):
        self.exercise([delivery(), OPTIONS, delivery("Done")], refused=True)
        self.exercise([delivery(), OPTIONS, delivery(), UPDATED, delivery()], 1, refused=True)
        self.exercise([delivery(), OPTIONS, delivery(), p.Conflict("timeout"), delivery("Done")], 1, refused=True)
        self.exercise([delivery(), OPTIONS, delivery(), UPDATED, delivery("Ready")], 1, refused=True)


if __name__ == "__main__":
    unittest.main()
