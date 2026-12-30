"""Render the two .ai4x trees for doc/spawn.md from this checkout and its CLI.

    sh utl/cabal.sh build exe:ai4x
    python3 -B utl/documentation/render-spawn-projection.py "$(sh utl/cabal.sh list-bin exe:ai4x)"

Append --check to compare without writing. Use the same CLI and checkout.
"""

import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIGURE = ROOT / "doc/spawn-projection.svg"
# Expand a directory and its ancestors to show more detail.
EXPAND = {"coordination"}
LABELS = {"same": "Identical", "edit": "Adapted", "keep": "ai4X only", "new": "New"}


def compare(cli):
    """Use tracked source paths only. Never inspect an existing target project."""
    names = subprocess.check_output(["git", "ls-files", "-z", "--", ".ai4x/"], cwd=ROOT)
    source = {}
    for name in names.decode().split("\0"):
        if not name:
            continue
        path = ROOT / name
        if path.resolve() != path or name.startswith(".ai4x/local/"):
            raise ValueError(f"Unexpected source path {name}")
        source[name.removeprefix(".ai4x/")] = path.read_bytes()

    with tempfile.TemporaryDirectory() as work:
        subprocess.run(["git", "init", "--quiet", "--template=", work], check=True)
        subprocess.run([cli, "spawn", "--bare", "."], cwd=work, check=True, stdout=subprocess.DEVNULL)
        memory = Path(work) / ".ai4x"
        target = {}
        for path in memory.rglob("*"):
            if path.is_symlink():
                raise ValueError(f"Unexpected link {path.name}")
            if path.is_file():
                target[path.relative_to(memory).as_posix()] = path.read_bytes()

    # Keep the annotated example honest if the handoff contract changes.
    route = "coordination/handoff.json"
    if (json.loads(source[route]) != {"state": "external", "binding": "../binding/github.json"}
            or json.loads(target[route]) != {"state": "not_started"}):
        raise ValueError("Review the handoff labels in the diagram and guide")
    paths = {name: "keep" for name in source.keys() - target.keys()}
    paths.update({name: "new" for name in target.keys() - source.keys()})
    for name in source.keys() & target.keys():
        paths[name] = "same" if source[name] == target[name] else "edit"
    return paths


def rows(paths, prefix=""):
    """Align corresponding entries, including ones present on only one side."""
    children = {}
    for path, state in paths.items():
        if path.startswith(prefix):
            name, slash, _ = path[len(prefix):].partition("/")
            children.setdefault(name + slash, Counter())[state] += 1
    for name in sorted(children, key=lambda n: (not n.endswith("/"), n.casefold(), n)):
        counts = children[name]
        left = counts.total() - counts["new"]
        right = counts.total() - counts["keep"]
        if len(counts) == 1:
            style = next(iter(counts))
            label = LABELS[style]
        elif counts["keep"] or counts["new"]:
            style, label = "part", "Selection"
        else:
            style, label = "edit", f'{counts["edit"]} adapted'
        yield prefix.count("/"), name, (left, right), style, label, prefix + name
        if name.endswith("/") and prefix + name[:-1] in EXPAND:
            yield from rows(paths, prefix + name)


def render(paths):
    counts = Counter(paths.values())
    totals = "   ·   ".join(f"{counts[key]} {label}" for key, label in
                            [("same", "identical"), ("edit", "adapted"), ("keep", "ai4X only"), ("new", "new")])
    lines = list(rows(paths))
    panel = max(350, max(depth * 16 + len(name) * 10 + 86 for depth, name, *_ in lines))
    w, h = 2 * panel + 184, 212 + len(lines) * 32
    center = w // 2
    roots = (26, w - panel - 26)
    title = "Project Memory in a new project"
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d" lang="en">',
        f'<title id="t">{title}</title><desc id="d">ai4x spawn --bare · {totals}</desc>',
        '<style>',
        'text{font-family:Arial,Helvetica,sans-serif;font-size:15px;fill:#1e3040}',
        '.bg{fill:#fff}.row{fill:#f4f7f9}.tree{stroke:#b9c9d4;fill:none}',
        '.heading{font-size:21px;font-weight:bold}.sub{fill:#536878;font-size:14px}',
        '.path,.folder,.root{font-family:Menlo,Consolas,monospace;font-size:15px}',
        '.folder,.root{font-weight:bold}.root{font-size:17px}.focus{fill:#e2ecfe}',
        '.same{fill:#116356}.edit,.part{fill:#214fa5}.keep{fill:#596675}.new{fill:#7946a0}',
        '.arrow{stroke:#597288;stroke-width:1.6;fill:none}',
        '@media(prefers-color-scheme:dark){.bg{fill:#17212b}.row{fill:#202d39}text{fill:#eef3f6}',
        '.tree,.arrow{stroke:#8095a9}.sub,.keep{fill:#bbcbda}.same{fill:#88e0c3}.focus{fill:#223e60}',
        '.edit,.part{fill:#9ac8ff}.new{fill:#d7adff}}',
        '</style>', '<rect class="bg" width="100%" height="100%"/>']

    def text(x, y, value, style, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{style}">{escape(str(value))}</text>')

    text(26, 35, title, "heading")
    text(w - 26, 35, "ai4x spawn --bare", "root", "end")
    text(26, 63, totals, "sub")
    for x, name, omitted in zip(roots, ["ai4X repository", "New project"], ["new", "keep"]):
        text(x, 101, name, "heading")
        text(x, 131, ".ai4x/", "root")
        text(x + panel, 131, f"{len(paths) - counts[omitted]} files", "sub", "end")
    svg.append(f'<path class="arrow" d="M{center - 40} 94h80m-8-7 8 7-8 7"/>')

    # Each side keeps its own last branch point at every visible depth.
    branches = [[(x + 6, 137)] for x in roots]
    for i, (depth, name, sizes, style, label, path) in enumerate(lines):
        y = 161 + 32 * i
        handoff = path == "coordination/handoff.json"
        if handoff or i % 2 == 0:
            fill = "focus" if handoff else "row"
            svg.append(f'<rect class="{fill}" x="14" y="{y - 21}" width="{w - 28}" height="31" rx="5"/>')
        for side, (root, size) in enumerate(zip(roots, sizes)):
            if not size:
                continue
            x, start = branches[side][depth]
            svg.append(f'<path class="tree" d="M{x} {start} V{y - 5} h10"/>')
            branches[side][depth:] = [(x, y - 5), (x + 16, y + 5)]
            folder = name.endswith("/")
            text(x + 16, y, name, "folder" if folder else "path")
            if folder:
                text(root + panel, y, size, "sub", "end")
            elif handoff:
                text(root + panel, y, ("GitHub", "not_started")[side], "sub", "end")
        text(center, y, label, style, "middle")
    text(26, h - 18, "Folder counts include subfolders.", "sub")
    return "\n".join(svg + ["</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cli", type=Path, help="Trusted ai4x executable built from this checkout")
    parser.add_argument("--check", action="store_true", help="Report a stale figure without writing")
    args = parser.parse_args()
    image = render(compare(args.cli.resolve(strict=True))).encode()
    if args.check:
        if not FIGURE.is_file() or FIGURE.read_bytes() != image:
            parser.error("Regenerate doc/spawn-projection.svg")
    else:
        FIGURE.write_bytes(image)
