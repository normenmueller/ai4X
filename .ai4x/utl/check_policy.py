"""Offline contract checks. A successful check grants no execution authority."""
import json
import re
import subprocess
import sys
from pathlib import Path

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
        file_at(root, path)
    require(sorted(data["assignments"].values()) == sorted(set(roles) - {data["primary"]}),
            "ambiguous or missing specialist")


def check_authority(policy):
    require(not policy["technical_permission_grants_authority"] and
            policy["remote_attribution"] == "actual actor", "permission is not authorization")
    require(set(policy["reserved"].values()) == {"Product Owner"}, "reserved authority changed")
    moves = policy["transitions"]
    by_target = {move["to"]: move for move in moves}
    require(len(by_target) == len(moves) and set(by_target) ==
            {"Ready", "In progress", "In review", "Done"}, "ambiguous or missing transition")
    stage = "Refinement"
    for target in ("Ready", "In progress", "In review", "Done"):
        rule = by_target[target]
        expected = policy["reserved"].get(target, "primary agent")
        require(rule["from"] == stage and rule["actor"] == expected, f"invalid move to {target}")
        stage = target
    require(by_target["Ready"].get("manual") is True and
            by_target["Ready"].get("authorizes") == ["implementation"], "personal Ready move required")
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
        for neighbor in item.get("distinguish_from", []):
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
            schema = load(file_at(repo, contract.relative_to(repo)))
            Draft202012Validator.check_schema(schema)
            validators[contract] = Draft202012Validator(schema, format_checker=FormatChecker())
        value = load(file_at(repo, path.relative_to(repo)))
        try:
            validators[contract].validate(value)
        except ValidationError as exc:
            raise ValueError(f"{path} {exc.json_path}: {exc.message}") from exc
        return value

    def project(name):
        return read(memory / name, memory / "schema" / (Path(name).stem + ".schema.json"))

    check_team(memory, project("team.json"))
    check_routes(memory, project("startup.json"))
    check_authority(project("governance/work-authority.json"))
    project("governance/quality/agentic-artifacts.json")
    project("governance/cold-start-verification.json")
    project("binding/work-continuity.json")
    check_index(corpus / "governance", read(corpus / "governance/index.json",
                                         corpus / "schema/governance-index.schema.json"))
    metadata = {}
    for path in sorted(pending.copy()):
        if path.name == "cap.compose.json":
            schema = (memory / "schema/role-composition.schema.json" if memory in path.parents
                      else corpus / "schema/composition.schema.json")
            read(path, schema)
        elif path.name.endswith(".meta.json"):
            data = read(path, corpus / "schema/capability-meta.schema.json")
            key = data["id"]
            require(path.name == key + ".meta.json" and path.with_name(key + ".md") in tracked,
                    f"mismatched metadata {path}")
            if corpus / "cognition/capability" in path.parents:
                require(key not in metadata, f"duplicate capability {key}")
                metadata[key] = data
    require(not pending, f"unexpected or unverified inputs {sorted(pending)}")
    for path in tracked:
        if corpus / "cognition/capability" in path.parents and path.suffix == ".md" and path.name not in {"README.md", "index.md"}:
            require(path.with_suffix(".meta.json") in tracked, f"missing metadata for {path}")
    check_inventory(metadata)
    print(f"[ai4x] JSON contracts: {len(validators)} schemas, {len(metadata)} inventory capabilities")


if __name__ == "__main__":
    try:
        verify(Path(__file__).resolve().parents[2])
    except (OSError, ValueError, SchemaError, subprocess.CalledProcessError) as error:
        sys.exit(f"[ai4x] policy: {error}")
