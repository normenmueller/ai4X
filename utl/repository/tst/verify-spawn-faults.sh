#!/bin/sh
set -eu

# Compile the cross-package test against the private modules in this checkout.
# Keep the application's public library surface and its runtime flags closed.
root=$(pwd)
tmp=$(mktemp -d "$root/.ai4x/local/build-tmp/spawn.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
cd src/lib/project
sh "$root/utl/cabal.sh" exec -- ghc -v0 -package ai4x-core -package optparse-applicative -package temporary -XGHC2024 -Wall -Werror -outputdir "$tmp" -isrc -i../../cli/src/lib \
  "$root/utl/repository/tst/SpawnFaults.hs" -o "$tmp/faults"
"$tmp/faults"

# A public client can inspect a path but cannot replace it by record update.
cat >"$tmp/Client.hs" <<'HS'
module Client where
import AI4X.Project
inspect :: RelativePath -> FilePath
inspect = relativePath
HS
check_client() {
  sh "$root/utl/cabal.sh" exec -- ghc -v0 -fno-code -package ai4x-project -outputdir "$tmp" "$tmp/Client.hs"
}
check_client
cat >>"$tmp/Client.hs" <<'HS'
escape :: RelativePath -> RelativePath
escape p = p { relativePath = "../foreign" }
HS
if check_client >"$tmp/log" 2>&1 || ! grep -q 'relativePath' "$tmp/log"; then
  cat "$tmp/log" >&2
  exit 1
fi
