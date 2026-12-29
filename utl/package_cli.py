"""Build a local, versioned Homebrew preview from the committed CLI sources."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / ".ai4x/local/cli-previews"
GMP = Path("/opt/homebrew/opt/gmp")
SERIES = "0.1.0-preview."


def output(*args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def next_version(directory, number):
    if not re.fullmatch(r"[1-9][0-9]*", number):
        raise ValueError("Use a positive decimal preview number without leading zeros")
    for path in directory.glob(f"ai4x-{SERIES}*.tgz"):
        if int(path.stem.removeprefix(f"ai4x-{SERIES}")) >= int(number):
            raise ValueError(f"Choose a newer preview than {path.name}")
    return SERIES + number


def runtime(arch, build, linkage, defined_symbols):
    target = re.search(r"platform\s+(?:1|MACOS)\s+minos\s+([0-9.]+)", build)
    if arch != "arm64" or not target:
        raise ValueError("Expected an arm64 macOS executable with a minimum OS version")
    libraries = [line.strip().split(" (", 1)[0] for line in linkage.splitlines()[1:]]
    # GHCup can link GMP objects from ghc-bignum even when otool lists only system libraries.
    if re.search(r"\s___gmp", defined_symbols):
        raise ValueError("Found embedded GMP symbols")
    gmp = str(GMP / "lib/libgmp.10.dylib")
    if gmp not in libraries or any(lib != gmp and not lib.startswith("/usr/lib/") for lib in libraries):
        raise ValueError(f"Expected Homebrew GMP and macOS system libraries, found {libraries}")
    return {"arch": arch, "min_macos": target[1], "libraries": libraries}


def licenses(plan, destination, src):
    """Follow just the executable's dependencies, including the GHC runtime."""
    units = {unit["id"]: unit for unit in plan["install-plan"]}
    store = Path(json.loads(output("cabal", "path", "--output-format=json"))["compiler"]["store-path"])
    docs = Path(output("ghc", "--print-libdir")).parents[2] / "share/doc/aarch64-osx-ghc-9.10.3"
    pending = [next(key for key, unit in units.items() if unit.get("component-name") == "exe:ai4x")]
    visited = set()
    destination.mkdir()
    for name in ("README", "COPYING", "COPYING.LESSERv3"):
        shutil.copyfile(GMP / name, destination / f"gmp-{name}")
    while pending:
        key = pending.pop()
        if key in visited:
            continue
        visited.add(key)
        unit = units[key]
        pending.extend(unit["depends"])
        if unit["pkg-name"] == "ai4x-cli":
            continue
        name = f'{unit["pkg-name"]}-{unit["pkg-version"]}'
        if unit["pkg-name"] in {"ai4x-core", "ai4x-project"}:
            source = src / "lib" / unit["pkg-name"].removeprefix("ai4x-")
        elif unit["type"] == "pre-existing":
            source = docs / ("ghc-9.10.3" if unit["pkg-name"] == "rts" else name)
        else:
            source = store / key / "share/doc"
        notices = list(source.glob("LICENSE*"))
        if not notices:
            raise ValueError(f"Missing license for {name} in {source}")
        for notice in notices:
            shutil.copyfile(notice, destination / f"{name}-{notice.name}")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack(directory, payload, version, commit, dependencies):
    manifest = dict(version=version, commit=commit, runtime=dependencies,
                    binary_sha256=sha256(payload / "ai4x"))
    (payload / "preview.json").write_text(json.dumps(manifest, indent=2) + "\n")
    archive = directory / f"ai4x-{version}.tgz"
    # Expose only complete archives and never replace a previously built package.
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        staged = Path(tmp) / archive.name
        with (gzip.GzipFile(staged, "wb", compresslevel=9, mtime=0) as compressed,
              tarfile.open(fileobj=compressed, mode="w") as package):
            for path in sorted(payload.rglob("*")):
                if path.is_file():
                    info = tarfile.TarInfo(path.relative_to(payload).as_posix())
                    info.mode = 0o755 if path.name == "ai4x" else 0o644
                    info.size = path.stat().st_size
                    with path.open("rb") as stream:
                        package.addfile(info, stream)
        archive.hardlink_to(staged)
    return archive


def build(number):
    version = next_version(OUTPUT, number)
    if (platform.system(), platform.machine()) != ("Darwin", "arm64"):
        raise ValueError("Build on native Apple Silicon macOS")
    if output("ghc", "--numeric-version") != "9.10.3" or output("cabal", "--numeric-version") != "3.16.1.0":
        raise ValueError("Use GHC 9.10.3 and Cabal 3.16.1.0")
    if output("git", "status", "--porcelain"):
        raise ValueError("Commit or set aside local changes before packaging")
    commit = output("git", "rev-parse", "HEAD")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUTPUT) as tmp:
        work = Path(tmp)
        # Exclude ignored Cabal overrides, stale build products and other local files.
        snapshot = work / "source.tar"
        subprocess.run(["git", "archive", "-o", snapshot, commit, "src/cli", "src/lib",
                        "src/cabal.project", "src/cabal.project.freeze", "src/res/skeleton/bare",
                        ".ai4x/agent", ".ai4x/team.json", ".ai4x/TEAM.md",
                        "src/res/corpus/governance/quality/requirements.md",
                        "LICENSES/CC-BY-4.0.txt"], cwd=ROOT, check=True)
        subprocess.run(["tar", "-xf", snapshot], cwd=work, check=True)
        src = work / "src"
        (src / "res/skeleton/bare/release").write_text(version + "\n")
        args = ["exe:ai4x", "--prefix=/usr/local", f"--ghc-options=-L{GMP}/lib -lgmp"]
        subprocess.run(["cabal", "build", *args], cwd=src, check=True)
        plan = json.loads((src / "dist-newstyle/cache/plan.json").read_text())
        payload = work / "package"
        payload.mkdir()
        binary = payload / "ai4x"
        shutil.copy(output("cabal", "list-bin", "-v0", *args, cwd=src), binary)
        subprocess.run(["strip", "-x", binary], check=True)
        subprocess.run(["codesign", "--force", "--sign", "-", binary], check=True)
        subprocess.run(["codesign", "--verify", "--strict", binary], check=True)
        if b"/Users/" in binary.read_bytes():
            raise ValueError("The packaged binary contains a local user path")
        dependencies = runtime(output("lipo", "-archs", binary), output("otool", "-l", binary),
                               output("otool", "-L", binary), output("nm", "-gU", binary))
        if (output(binary, "--version", cwd=work) != "ai4X, v0.1, (C) 2026 nemron"
                or "Usage: ai4x" not in output(binary, "--help", cwd=work)):
            raise ValueError("Unexpected CLI version or help")
        completion = payload / "completions"
        completion.mkdir()
        for name in ("ai4x.bash", "_ai4x", "ai4x.fish"):
            shutil.copyfile(src / "cli/completions" / name, completion / name)
        shutil.copyfile(src / "cli/LICENSE", payload / "LICENSE")
        licenses(plan, payload / "licenses", src)
        shutil.copyfile(work / "LICENSES/CC-BY-4.0.txt", payload / "licenses/CC-BY-4.0.txt")
        shutil.copyfile(src / "res/skeleton/bare/attribution.md", payload / "licenses/attribution.md")
        archive = pack(OUTPUT, payload, version, commit, dependencies)
        print(f"{commit}  {version}  macOS {dependencies['min_macos']}+ arm64")
        print(f"{sha256(archive)}  {archive}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", help="next unused preview number, e.g. 1")
    try:
        build(parser.parse_args().number)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Preview build failed: {error}")
