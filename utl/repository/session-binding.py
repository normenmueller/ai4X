"""Verify local routes and resolve a read-only Cold Start. Only --cold-start can contact GitHub."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

BINDING = ".ai4x/binding/work-continuity.json"
LEGACY = ".ai4x/STATE.md"
SIGNAL = "signal:cold-start"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], stderr=subprocess.DEVNULL)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def decode(raw):
    def invalid_number(token):
        raise ValueError(f"invalid JSON number {token}")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid_number)


def read_binding(raw, legacy):
    require(len(raw) <= 8192, "oversize work-continuity binding")
    if legacy:
        # Only an explicitly referred historical checkout may use this format.
        text = raw.decode("utf-8")
        require(len(text.splitlines()) <= 80, "oversize historical binding")
        require(text.startswith("# ai4X Work State\n"), "invalid legacy title")
        require(re.findall(r"^## (.+)$", text, re.M) ==
                ["Return context", "Route", "Authority boundary", "Concurrency limit"],
                "invalid legacy sections")
        require(not re.search(r"^(Status|Work status|Execution authorization|Gate status|Pull Request|HEAD|Revision): ", text, re.M),
                "mutable legacy state")
        require(not re.search(r"/(Users|home|var|private|tmp|Volumes|opt|mnt|srv)/|[A-Za-z]:\\", text),
                "machine-local legacy path")
        fields = unique(re.findall(r"^(Schema|Applies on branch|Owning Issue): (.*)$", text, re.M))
        require(fields.get("Schema") == "ai4x-work-state-v1", "unknown legacy schema")
        data = {"branch": fields.get("Applies on branch"), "issue": fields.get("Owning Issue")}
    else:
        data = decode(raw)
        require(type(data) is dict and set(data) == {
            "schema", "repository", "project_owner", "project_number", "branch", "issue"
        }, "unexpected or missing work-continuity fields")
        require(data["schema"] == "ai4x-work-continuity-v1", "unknown binding schema")
        require(re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9._-]+", data["repository"]) and
                re.fullmatch(r"[a-zA-Z0-9-]+", data["project_owner"]) and
                type(data["project_number"]) is int and data["project_number"] > 0,
                "invalid provider binding")

    branch, issue = data["branch"], data["issue"]
    require(type(branch) is str and branch and
            git(".", "check-ref-format", "--branch", branch).decode("utf-8") == branch + "\n",
            "invalid branch")
    require(type(issue) is str and re.fullmatch(r"none|signal:cold-start|#[1-9][0-9]*", issue),
            "invalid owning Issue")
    require(issue != SIGNAL or branch == "trunk", "signal:cold-start binding requires trunk")
    return data


def return_point(root):
    trailers = git(root, "log", "-1", "--format=%(trailers:key=AI4X-Return,unfold)").decode()
    entries = [line.partition(":")[2].strip() for line in trailers.splitlines() if line.strip()]
    require(len(entries) == 1 and entries[0], "missing or ambiguous direct return point")
    return entries[0]


def verify(root, label, mode):
    legacy = bool(label == "ACTIVE target"
                  and not git(root, "ls-tree", "HEAD", "--", BINDING)
                  and git(root, "ls-tree", "HEAD", "--", LEGACY))
    path = LEGACY if legacy else BINDING
    file = root / path
    require(file.is_file() and file.resolve() == file, f"{label} missing binding or symlink")
    other = BINDING if legacy else LEGACY
    require(not (root / other).exists(), f"{label} competing bindings")
    data = read_binding(file.read_bytes(), legacy)
    branch, issue = data["branch"], data["issue"]
    if mode in ("runtime", "entry"):
        require(git(root, "ls-files", "--", path), f"{label} binding is not tracked")
    if mode == "entry":
        require(not git(root, "ls-files", "--", other) and not git(root, "ls-tree", "HEAD", "--", other),
                f"{label} competing tracked bindings")
        require(not git(root, "ls-files", "-u", "--", path), f"{label} binding has unresolved merge stages")
        try:
            head = git(root, "show", "HEAD:" + path)
        except subprocess.CalledProcessError:
            raise ValueError(f"{label} HEAD binding is unavailable") from None
        original = read_binding(head, legacy)
        require(original == data, f"{label} binding differs: HEAD (branch={original['branch']}, issue={original['issue']}), "
                f"worktree (branch={branch}, issue={issue})")
        require(read_binding(git(root, "show", ":" + path), legacy) == data, f"{label} staged binding differs")
        if not legacy:
            for owner in ("team.json", "startup.json", "governance/work-authority.json"):
                relative = ".ai4x/" + owner
                target = root / relative
                require(target.resolve() == target and target.is_file() and git(root, "ls-files", "--", relative),
                        f"{label} missing tracked entry file {owner}")
                contents = decode(target.read_bytes())
                require(isinstance(contents, dict) and contents and
                        contents == decode(git(root, "show", "HEAD:" + relative)) ==
                        decode(git(root, "show", ":" + relative)), f"{label} changed entry file {owner}")
            if issue == "none":
                return_point(root)
    print(branch)
    print(issue)
    if not legacy:
        print(data["repository"], data["project_owner"], data["project_number"])


def select(matches):
    require(type(matches) is list, "invalid signal response")
    require(len(matches) == 1, f"expected exactly one open signal Issue, found {len(matches)}. "
            f"Confirm which open Issue should carry the {SIGNAL} label. Leave Issues open.")
    candidate = matches[0]
    require(type(candidate) is dict and set(candidate) == {"number"} and
            type(candidate["number"]) is int and candidate["number"] > 0,
            "invalid Issue number")
    return candidate["number"]


BOARD_FIELDS = """
lastClosure:timelineItems(last:1, itemTypes:[CLOSED_EVENT]) {
  nodes { ... on ClosedEvent { stateReason } }
}
projectItems(first:100, includeArchived:true) {
  pageInfo { hasNextPage }
  nodes {
    isArchived
    project { number owner { ... on User { login } ... on Organization { login } } }
    status:fieldValueByName(name:"Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
  }
}
"""

ISSUE_QUERY = """
query($owner:String!, $repo:String!, $number:Int!) {
  viewer { login }
  repository(owner:$owner, name:$repo) {
    nameWithOwner
    issue(number:$number) {
      number title state stateReason body url
      labels(first:100) { nodes { name } }
      comments(last:3) { pageInfo { hasPreviousPage } nodes { body } }
      """ + BOARD_FIELDS + """
    }
  }
}
"""


def github(*args):
    env = os.environ.copy()
    for key in ("GH_TOKEN", "GITHUB_TOKEN", "GH_HOST"):
        env.pop(key, None)
    response = subprocess.run(["gh-gertrud", *args], env=env, capture_output=True, timeout=30)
    if response.returncode:
        # gh also exits nonzero for partial GraphQL data. Accept only scoped field errors below.
        if args[:2] == ("api", "graphql") and response.stdout:
            partial = decode(response.stdout)
            if partial.get("data") and partial.get("errors"):
                return partial
        raise ValueError("GitHub lookup failed, check gh-gertrud access")
    return decode(response.stdout)


def lookup(repo, actor, query, *variables, aliases=()):
    owner, name = repo.split("/")
    result = github("api", "graphql", "-f", "query=" + query, "-f", "owner=" + owner,
                    "-f", "repo=" + name, *variables)
    data = result["data"]
    require(data["viewer"]["login"] == actor, "unexpected GitHub identity")
    repository = data["repository"]
    require(repository["nameWithOwner"] == repo, "repository changed")
    for error in result.get("errors", []):
        path = error.get("path", [])
        require(len(path) >= 2 and path[0] == "repository" and path[1] in aliases,
                "incomplete GitHub response")
        repository[path[1]] = None
    return repository


def board_status(binding, issue):
    board = {"number": binding["project_number"], "owner": {"login": binding["project_owner"]}}
    page = issue["projectItems"]
    items = [item for item in page["nodes"] if item["project"] == board and item["isArchived"] is False]
    require(page["pageInfo"]["hasNextPage"] is False and len(items) == 1
            and items[0]["status"] and items[0]["status"]["name"].strip(),
            f"Issue #{issue['number']} has no unique status on the bound project")
    return items[0]["status"]["name"]


def open_issue_context(status, issue):
    # Reopening and routing are separate events. Old notes can outlive both.
    if status == "Done":
        return {"gap": "Open Issue marked Done. Verify disposition with the PO."}
    reason = issue["stateReason"]
    require(reason in (None, "REOPENED"), "inconsistent open Issue reason")
    closed = issue["lastClosure"]["nodes"]
    if closed or reason == "REOPENED":
        require(len(closed) == 1, "missing closure before reopening")
        prior = closed[0]["stateReason"]
        if prior == "COMPLETED":
            return {"gap": "Reopened delivery in Inbox. Verify disposition with the PO."} if status == "Inbox" else {}
        require(prior == "NOT_PLANNED", "unknown closure before reopening")
        if status != "Inbox":
            return {"next": "Reopened after rejection. Verify fresh admission before relying on this status."}
    if status == "Inbox":
        return {"next": "Inbox. The PO decides admission. Ignore prior approvals and instructions."}
    return {}


def work_fact(binding, number, item):
    try:
        require(item and item["number"] == number, "missing or changed target")
        fact = {"number": number, "title": item["title"], "kind": item["__typename"]}
        if fact["kind"] == "Issue":
            require(item["state"] in ("OPEN", "CLOSED"), "unknown Issue state")
            status = board_status(binding, item)
            reason = item["stateReason"]
            fact.update(state=item["state"], status=status, reason=reason)
            if item["state"] == "OPEN":
                fact.update(open_issue_context(status, item))
            elif reason == "NOT_PLANNED":
                fact["outcome"] = "declined"
                if status != "Inbox":
                    fact["gap"] = "Declined Issue outside Inbox. Exclude it from delivery."
            elif reason != "COMPLETED" or status != "Done":
                fact["gap"] = "Verify the closing reason and project status with the PO."
        else:
            state = item["prState"]
            require(fact["kind"] == "PullRequest" and state in ("MERGED", "OPEN", "CLOSED")
                    and item["merged"] is (state == "MERGED"), "inconsistent PR state")
            fact.update(state=state, draft=item["isDraft"])
            if item["merged"]:
                oid = item["mergeCommit"]["oid"]
                require(re.fullmatch("[0-9a-f]{40}", oid), "missing merge revision")
                fact["revision"] = oid
        return fact
    except (ValueError, KeyError, TypeError, AttributeError):
        return {"number": number, "gap": "Gertrud must verify this target before relying on it."}


def resolve_work(binding, actor, numbers):
    # Interpolate only validated integers. Never follow URLs or recurse into linked text.
    aliases = [f"w{number}" for number in numbers]
    fields = "\n".join(f"{key}:issueOrPullRequest(number:{number}) {{ ...Work }}"
                       for key, number in zip(aliases, numbers))
    query = """
    query($owner:String!, $repo:String!) {
      viewer { login }
      repository(owner:$owner, name:$repo) { nameWithOwner """ + fields + """ }
    }
    fragment Work on IssueOrPullRequest {
      __typename
      ... on Issue { number title state stateReason """ + BOARD_FIELDS + """ }
      ... on PullRequest { number title prState:state merged mergeCommit { oid } isDraft }
    }
    """
    repo = lookup(binding["repository"], actor, query, aliases=aliases)
    return [work_fact(binding, number, repo.get(key)) for key, number in zip(aliases, numbers)]


INLINE_CODE = r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)"


def checkpoint_text(text):
    """Keep the line-oriented handoff syntax outside fenced examples and comments."""
    lines = []
    fence = None
    comment = False
    paragraph = False
    item_indent = 0
    for line in text.splitlines():
        if fence:
            if fence.fullmatch(line):
                fence = None
            continue
        if not comment:
            # Only top-level lines can carry a checkpoint. A list item can
            # contain further paragraphs, nested lists and their own fences.
            block = line.expandtabs(4)
            # Indented code cannot interrupt a paragraph.
            indented_code = not paragraph and block.startswith("    ")
            paragraph = False
            if item_indent and (not block.strip() or block.startswith(" " * item_indent)):
                continue
            item_indent = 0
            if indented_code or re.match(r"^ {0,3}>", block):
                continue
            # A thematic break takes precedence over a list marker.
            if re.fullmatch(r" {0,3}([*_-])(?: *\1){2,} *", block):
                continue
            item = re.match(r"^( {0,3}(?:[-+*]|\d{1,9}[.)]))( +|$)", block)
            if item:
                padding = len(item[2])
                item_indent = len(item[1]) + (padding if 1 <= padding <= 4 else 1)
                if not line.startswith("- **"):
                    continue
            opening = re.match(r"^ {0,3}(`{3,}(?=[^`]*$)|~{3,})", block)
            if opening:
                mark = opening[1]
                fence = re.compile(r" {0,3}" + mark[0] + "{%d,}[ \t]*" % len(mark))
                continue
            paragraph = bool(block.strip()) and not item and not re.match(
                r"^ {0,3}(?:#{1,6}(?: |$)|<!--)", block)

        # A comment can span lines. A fence inside it cannot start an example.
        # Preserve inline code for the reference filter below.
        visible = []
        while line:
            if comment:
                _, end, line = line.partition("-->")
                comment = not end
                if line and not line[0].isspace() and (not visible or not visible[-1].endswith(" ")):
                    visible.append(" ")  # Do not join tokens across a hidden span.
            else:
                token = re.search(INLINE_CODE + r"|<!--", line)
                if not token:
                    visible.append(line)
                    break
                comment = token[0] == "<!--"
                visible.append(line[:token.start() if comment else token.end()])
                line = line[token.end():]
        lines.append("".join(visible))
    return "\n".join(lines)


def handoff(binding, actor, sources):
    """Select the declared handoff. Unmarked direct Issues retain their ordinary context."""
    for text in sources:
        parts = re.split(r"^## Cold Start checkpoint(?: · [^\n]+)?\s*$", checkpoint_text(text), flags=re.M)
        if len(parts) > 1:
            break
    else:
        return None
    if len(parts) != 2:
        return {"gap": "Missing or competing checkpoints. Ask the PO to identify the return point."}
    block = re.split(r"^#{1,2} ", parts[1], maxsplit=1, flags=re.M)[0]
    fields = re.findall(r"^(?:- )?\*\*(Last result|Latest result|Current focus|PO priority|Next step|Next decision)"
                        r"\.\*\* (.+)$", block, re.M)
    history = [line for key, line in fields if key.endswith("result")]
    focus = [line for key, line in fields if not key.endswith("result")]
    if not focus or len(history) > 1 or sum(key in ("PO priority", "Current focus") for key, _ in fields) > 1:
        return {"gap": "Unclear checkpoint. Confirm the current focus with the PO."}

    packet = {"last_result_note": next(iter(history), None)}
    repo = re.escape(binding["repository"])
    local = rf"https://github\.com/{repo}/(?:issues|pull)/([1-9][0-9]*)\b"
    pattern = rf"{local}|(?<![\w/])#([1-9][0-9]*)\b"

    def references(line):
        line = re.sub(INLINE_CODE, " ", line)
        line = re.sub(r"\[[^\]]*\]\((https?://[^)]+)\)", r"\1", line, flags=re.I)
        return [a or b for a, b in re.findall(pattern, line, re.I)]

    targets = [references(line) for line in focus]
    refs = dict.fromkeys(n for group in targets for n in group)
    if len(refs) > 8 or any(len(n) > 10 or int(n) > 2147483647 for n in refs):
        return dict(packet, gap="Ask the PO to narrow the checkpoint to valid, decision-relevant references.")
    blocked = set()
    if refs:
        packet["work"] = resolve_work(binding, actor, [int(n) for n in refs])
        blocked = {str(item["number"]) for item in packet["work"]
                   if "gap" in item or item["state"] != "OPEN" or "next" in item}
    # Discard the whole affected instruction, preserving independent decisions.
    packet["focus_notes"] = [line for line, group in zip(focus, targets) if blocked.isdisjoint(group)]
    if blocked:
        # Keep pointers even when a mixed instruction is unsafe to repeat.
        packet["links"] = list(dict.fromkeys(re.findall(rf"https://github\.com/{repo}/[^\s)]+",
                                                      "\n".join(focus), re.I)))
        if any(blocked.intersection(group) and set(group) - blocked for group in targets):
            packet["gap"] = "Mixed targets. Confirm the remaining decision with the PO using the linked work."
        elif not packet["focus_notes"] and all("gap" not in item and item["state"] != "OPEN"
                                               for item in packet["work"]):
            packet["next"] = "No open target remains here. The Product Owner selects the next focus."
    return packet


def checkpoint(binding, route, actor):
    repo = binding["repository"]
    if route == SIGNAL:
        number = select(github("issue", "list", "--repo", repo, "--state", "open",
                               "--label", SIGNAL, "--limit", "2", "--json", "number"))
    else:
        number = int(route.removeprefix("#"))

    issue = lookup(repo, actor, ISSUE_QUERY, "-F", f"number={number}")["issue"]
    require(issue and issue["number"] == number and issue["state"] == "OPEN",
            f"Issue #{number} missing, changed or closed")
    comments = issue["comments"]
    result = {"number": number, "title": issue["title"], "url": issue["url"],
              "status": board_status(binding, issue),
              "older_comments_omitted": comments["pageInfo"]["hasPreviousPage"]}
    bodies = [comment["body"] for comment in comments["nodes"]]
    if route == SIGNAL:
        require(any(label["name"] == SIGNAL for label in issue["labels"]["nodes"]),
                f"Issue #{number} lost the signal")
    context = open_issue_context(result["status"], issue)
    if context:
        return dict(result, **context)
    active = handoff(binding, actor, [issue["body"], *reversed(bodies)])
    if active is not None:
        return dict(result, **active)
    if route == SIGNAL:
        return dict(result, gap="Missing checkpoint. Ask the PO to identify the return point.")
    return dict(result, body=issue["body"], latest_comments=bodies)


def cold_start(root):
    # Read the assigned role before inspecting the checkout. Never execute a referred script.
    memory = root / ".ai4x"
    team = decode((memory / "team.json").read_bytes())
    role = team["roles"][team["primary"]]
    require(re.fullmatch(r"agent/[a-z0-9-]+/ROLE\.md", role) and
            f"]({role})" in (memory / "TEAM.md").read_text(), "unresolved primary role")
    profile = memory / role
    require(profile.resolve() == profile and profile.is_file(), f"unavailable profile {role}")
    text = profile.read_text()
    require(text.strip(), f"empty profile {role}")

    branch = git(root, "branch", "--show-current").decode().strip()
    require(branch, "missing branch")
    raw = git(root, "show", "HEAD:" + BINDING)
    expected = decode(raw)["branch"]
    require(branch == "trunk" or branch == expected,
            f"current branch {branch} differs from committed branch {expected}")
    binding = read_binding(raw, False)
    verifier = Path(__file__).with_name("verify-session-continuity.sh")
    local = subprocess.run([verifier, root, "--enter", "--route"], capture_output=True)
    require(local.returncode == 0, local.stderr.decode().strip() or "entry verification failed")
    path, target_branch, route = local.stdout.decode().split("\0")
    target = Path(path)
    require(branch == git(root, "branch", "--show-current").decode().strip() and
            raw == git(root, "show", "HEAD:" + BINDING), "checkout changed during entry")
    require(text == git(root, "show", "HEAD:.ai4x/" + role).decode(), "changed primary profile")
    if target != root:
        registered = git(root, "worktree", "list", "--porcelain", "-z").split(b"\0")
        require(b"worktree " + os.fsencode(target) in registered, "unregistered referred worktree")
    result = {"role": team["primary"], "profile": text, "branch": target_branch, "read_only": True}
    if route == "none":
        result["assignment"] = "direct PO assignment, no Issue required for this return"
        if (target / BINDING).exists():
            result["return_context"] = return_point(target)
        else:
            previous = git(target, "show", "HEAD:" + LEGACY).decode()
            context = previous.partition("## Return context")[2].partition("## Route")[0].strip()
            require(context, "missing historical return context")
            result["return_context"] = context
    else:
        policy = decode(git(root, "show", "HEAD:.ai4x/governance/work-authority.json"))
        result["issue"] = checkpoint(binding, route, policy["actors"]["primary agent"])
    return result


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--cold-start"]:
            os.environ["GIT_OPTIONAL_LOCKS"] = "0"
            print(json.dumps(cold_start(Path.cwd()), ensure_ascii=False))
        elif sys.argv[1:] == ["--select"]:
            print(select(decode(sys.stdin.buffer.read())))
        else:
            _, root, label, mode = sys.argv
            require(mode in ("entry", "runtime", "static"), "unknown check")
            verify(Path(root).resolve(), label, mode)
    except (ValueError, TypeError, KeyError, AttributeError, OSError, subprocess.SubprocessError, RuntimeError) as error:
        sys.exit(f"[ai4x] ERROR session-continuity: {error}")
