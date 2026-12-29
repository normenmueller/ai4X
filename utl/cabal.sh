#!/bin/sh
# Cabal's package monitor cannot see Project Memory outside the package.
# Partition build products by the actual projection, including the release.
set -eu
root=$(CDPATH= cd "$(dirname "$0")/.." && pwd -P)
key=$(python3 -I -c '
import hashlib, subprocess, sys
data = subprocess.check_output([sys.executable, "-I", sys.argv[1]])
print(hashlib.sha256(data).hexdigest())
' "$root/src/lib/project/assemble.py")
exec cabal --project-dir="$root/src" --builddir="$root/src/dist-newstyle/$key" "$@"
