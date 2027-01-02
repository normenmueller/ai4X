"""Offline contract checks. A successful check grants no execution authority."""
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker, SchemaError, ValidationError


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key {key}")
        result[key] = value
    return result


def invalid_number(value):
    raise ValueError(f"invalid JSON number {value}")


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique,
                          parse_constant=invalid_number)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def file_at(root, name):
    path = root / name
    require(not Path(name).is_absolute() and ".." not in Path(name).parts and
            path.resolve() == path and path.is_file() and path.stat().st_size,
            f"missing, empty or unsafe target {name}")
    return path


def check_team(root, data):
    roles = data["roles"]
    require(data["primary"] == "principal-adviser" and data["default"] == "primary agent",
            "primary agent must handle direct work")
    require(data["remote_mutation_executor"] == "primary agent" and data["review_independence"],
            "review independence or remote actor changed")
    for role, path in roles.items():
        require(path == f"agent/{role}/ROLE.md", f"wrong profile for {role}")
        profile = file_at(root, path).read_text(encoding="utf-8")
        require(profile.splitlines()[0].casefold() == "# " + role.replace("-", " "),
                f"profile heading does not match {role}")
    tasks = list(data["assignments"].values())
    for task in tasks:
        require(task["method"] not in task.get("required_methods", []), "repeated assignment method")
    labels = {" ".join(task["deliverable"].casefold().split()) for task in tasks}
    require(len(labels) == len(tasks) and
            sorted(task["role"] for task in tasks) == sorted(set(roles) - {data["primary"]}),
            "ambiguous or missing specialist")


def check_authority(policy):
    require(not policy["technical_permission_grants_authority"] and
            policy["remote_attribution"] == "actual actor", "permission is not authorization")
    require(set(policy["reserved"].values()) == {"Product Owner"}, "reserved authority changed")
    accounts = policy["actors"]
    require(len({login.casefold() for login in accounts.values()}) == len(accounts),
            "owner and agent must be distinct")
    datetime.strptime(policy["inbox_required_after"], "%Y-%m-%dT%H:%M:%SZ")
    migration = policy["inbox_migration"]
    require(sorted(entry["number"] for entry in migration) == [96, 103, 105, 179],
            "unexpected Inbox migration scope")
    ids = [row[field] for row in migration for field in ("item", "issue", "cleared")]
    require(len(set(ids)) == len(ids), "ambiguous Inbox migration identity")
    moves = policy["transitions"]
    by_target = {move["to"]: move for move in moves}
    require(len(by_target) == len(moves) and set(by_target) ==
            {"Backlog", "Ready", "In progress", "In review", "Done"}, "ambiguous or missing transition")
    stage = "Refinement"
    for target in ("Ready", "In progress", "In review", "Done"):
        rule = by_target[target]
        expected = policy["reserved"].get(target, "primary agent")
        require(rule["from"] == stage and rule["actor"] == expected, f"invalid move to {target}")
        stage = target
    admission = by_target["Backlog"]
    require(admission["from"] == "Inbox" and admission["actor"] == policy["reserved"]["Backlog"]
            and admission.get("manual") is True and admission.get("authorizes") == ["backlog admission"],
            "personal Inbox admission required")
    require(by_target["Ready"].get("manual") is True and
            by_target["Ready"].get("authorizes") == ["implementation"], "personal Ready move required")
    for target, conditions in (
        ("In progress", {"open Story", "verified personal Ready move", "unchanged scope",
                         "dependencies satisfied", "actual start"}),
        ("In review", {"independent review", "published reviewable PR",
                       "required checks passed", "acceptance evidence"}),
    ):
        require(set(by_target[target].get("requires", [])) == conditions,
                f"missing or unexpected conditions for {target}")
    require(by_target["Done"].get("automatic_effect") == "PO squash merge with explicit closing keyword",
            "invalid automatic closure")


def check_routes(root, routes):
    for ref in routes.values():
        path, _, anchor = ref.partition("#")
        text = file_at(root, path).read_text(encoding="utf-8")
        if anchor:
            headings = re.findall(r"^#+ (.+)$", text, re.M)
            require(anchor in {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings},
                    f"missing route {ref}")


def check_graph(edges):
    done = set()

    def visit(key, pending):
        require(key in edges, f"unknown prerequisite {key}")
        require(key not in pending, f"cyclic dependency at {key}")
        if key in done:
            return
        for other in edges[key]:
            visit(other, pending | {key})
        done.add(key)

    for name in edges:
        visit(name, set())


def check_index(root, index):
    entries = index["library"]
    graph = {row["path"]: row["depends_on"] for row in entries}
    require(len(graph) == len(entries), "duplicate governance contract")
    for name in graph:
        file_at(root, name)
    check_graph(graph)
    for task, paths in index["tasks"].items():
        require(set(paths) <= graph.keys(), f"unknown contract for {task}")


def check_inventory(metadata):
    graph = {name: item.get("requires", []) for name, item in metadata.items()}
    check_graph(graph)
    for name, item in metadata.items():
        for other in item.get("conflicts", []):
            require(other != name and other in metadata and name in metadata[other].get("conflicts", []),
                    f"invalid or asymmetric conflict {name} / {other}")
        neighbors = item.get("distinguish_from", [])
        require(len(neighbors) == len({row["id"] for row in neighbors}), f"duplicate neighbor of {name}")
        for neighbor in neighbors:
            require(neighbor["id"] in metadata and neighbor["id"] != name,
                    f"unknown or self-referencing neighbor of {name}")
        seen = set()
        todo = [name]
        while todo:
            current = todo.pop()
            if current not in seen:
                seen.add(current)
                todo.extend(graph[current])
        for member in seen:
            require(seen.isdisjoint(metadata[member].get("conflicts", [])),
                    f"conflicting prerequisites of {name}")


def check_sources(data, path):
    for source in data.get("sources", []):
        try:
            url = urlsplit(source["url"])
            require(url.hostname and url.port != 0, "missing host or invalid port")
        except ValueError as exc:
            raise ValueError(f"{path}: invalid source URL {source['url']}") from exc


def selection_cells(meta):
    def ids(field):
        return "`[" + ", ".join(meta.get(field, [])) + "]`"

    boundaries = [row["id"] + ": " + row["boundary"] for row in meta["distinguish_from"]]
    return ["<br>".join(meta["do_not_use_when"]) or "`[]`", "<br>".join(boundaries) or "`[]`",
            ids("requires"), ids("conflicts")]


def check_selection_indexes(root, tracked, metadata, paths):
    seen = set()
    for path in sorted(tracked):
        if path.name != "index.md" or root not in path.parents:
            continue
        for line in file_at(root, path.relative_to(root)).read_text(encoding="utf-8").splitlines():
            if not line.startswith("| `"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            name = cells[0].strip("`")
            require(name in metadata and name not in seen, f"{path}: unknown or repeated {name}")
            seen.add(name)
            relative = paths[name].relative_to(path.parent).as_posix()
            require(len(cells) == 8 and f"]({relative})" in cells[1], f"{path}: wrong link for {name}")
            contract = paths[name].read_text(encoding="utf-8")
            expected = []
            for heading in ("Purpose", "Trigger"):
                section = re.search(rf"^## {heading}\n\n(.+?)(?:\n\n|\Z)", contract, re.M | re.S)
                require(section, f"{paths[name]}: missing {heading}")
                expected.append(" ".join(section[1].splitlines()))
            expected.extend(selection_cells(metadata[name]))
            require(cells[2:] == expected, f"{path}: refresh {name} with " + " | ".join(expected))
    require(seen == metadata.keys(), f"missing index entries {sorted(metadata.keys() - seen)}")


def validator(path):
    schema = load(path)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def verify(repo):
    memory = repo / ".ai4x"
    corpus = repo / "src/res/corpus"
    files = subprocess.check_output(
        ["git", "-C", str(repo), "ls-files", "-z", "--", ".ai4x", "src/res/corpus"]
    ).decode().split("\0")
    tracked = {repo / f for f in files if f}
    pending = {p for p in tracked if p.suffix in {".json", ".yaml", ".yml"}}
    validators = {}

    def read(path, contract):
        require(path in pending, f"missing or reused input {path}")
        pending.remove(path)
        if contract not in validators:
            require(contract in pending, f"missing contract {contract}")
            pending.remove(contract)
            validators[contract] = validator(file_at(repo, contract.relative_to(repo)))
        value = load(file_at(repo, path.relative_to(repo)))
        try:
            validators[contract].validate(value)
        except ValidationError as exc:
            raise ValueError(f"{path} {exc.json_path}: {exc.message}") from exc
        return value

    def project(name):
        return read(memory / name, memory / "schema" / (Path(name).stem + ".schema.json"))

    def require_document(root, name):
        path = file_at(root, name)
        require(path in tracked and path.suffix == ".md", f"untracked or non-Markdown target {path}")

    team = project("team.json")
    routes = project("startup.json")
    for ref in list(team["roles"].values()) + list(routes.values()):
        require_document(memory, ref.partition("#")[0])
    profiles = {p.relative_to(memory).as_posix() for p in tracked if p.parent.parent == memory / "agent"
                and p.name == "ROLE.md"}
    require(profiles == set(team["roles"].values()), "unrouted specialist profile")
    check_team(memory, team)
    check_routes(memory, routes)
    check_authority(project("governance/work-authority.json"))
    project("governance/quality/agentic-artifacts.json")
    project("governance/cold-start-verification.json")
    project("coordination/handoff.json")
    read(memory / "binding/github.json", memory / "schema/work-continuity.schema.json")
    index = read(corpus / "governance/index.json", corpus / "schema/governance-index.schema.json")
    for row in index["library"]:
        require_document(corpus / "governance", row["path"])
    check_index(corpus / "governance", index)

    # Preserve the historical proposal without imposing it on source pairs.
    draft = corpus / "schema/capability-meta.schema.json"
    require(draft in pending, "missing metadata proposal")
    pending.remove(draft)
    Draft202012Validator.check_schema(load(file_at(repo, draft.relative_to(repo))))
    metadata = {}
    paths = {}
    for path in sorted(pending.copy()):
        if path.name == "cap.compose.json":
            schema = (memory / "schema/role-composition.schema.json" if memory in path.parents
                      else corpus / "schema/composition.schema.json")
            read(path, schema)
        elif path.name.endswith(".meta.json"):
            data = read(path, corpus / "schema/capability-source.schema.json")
            check_sources(data, path)
            key = data["id"]
            require(path.name == key + ".meta.json" and path.with_name(key + ".md") in tracked,
                    f"mismatched metadata {path}")
            require_document(path.parent, key + ".md")
            if corpus / "cognition/capability" in path.parents:
                require(key not in metadata, f"duplicate capability {key}")
                metadata[key] = data
                paths[key] = path.with_name(key + ".md")
    require(not pending, f"unexpected or unverified inputs {sorted(pending)}")
    for path in tracked:
        if corpus / "cognition/capability" in path.parents and path.suffix == ".md" and path.name not in {"README.md", "index.md"}:
            require(path.with_suffix(".meta.json") in tracked, f"missing metadata for {path}")
    check_inventory(metadata)
    check_selection_indexes(corpus / "cognition/capability", tracked, metadata, paths)
    print(f"[ai4x] JSON contracts: {len(validators)} active schemas, 1 draft, {len(metadata)} inventory capabilities")


if __name__ == "__main__":
    try:
        verify(Path(__file__).resolve().parents[2])
    except (OSError, ValueError, SchemaError, subprocess.CalledProcessError) as error:
        sys.exit(f"[ai4x] policy: {error}")
