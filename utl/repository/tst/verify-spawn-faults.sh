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
