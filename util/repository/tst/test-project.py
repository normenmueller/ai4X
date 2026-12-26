"""Offline checks for project operations. No GitHub writes or credentials."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "github"))
import project as p


def issue(number, status):
    item = dict(id="item", project=dict(id="project", number=3, owner=dict(login="normenmueller")),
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

    def test_untrusted_or_incomplete_item(self):
        for change in ({"isArchived": True}, {"project": dict(number=4, owner={"login": "elsewhere"})}):
            entry = issue(1, "Backlog")
            entry["projectItems"]["nodes"][0].update(change)
            with self.assertRaises(p.Conflict):
                p.membership(entry)


if __name__ == "__main__":
    unittest.main()
