# Install the ai4X CLI

From the root of a source checkout, use GNU Make, GHC 9.10.3 and Cabal 3.16.1.0. On a fresh Cabal setup, run `cabal update` once to fetch the package index.

| Destination | Build and install | Remove |
| --- | --- | --- |
| `/usr/local/bin/ai4x` | `make install` | `make uninstall` |
| `$HOME/.local/bin/ai4x` | `make install PREFIX="$HOME/.local"` | `make uninstall PREFIX="$HOME/.local"` |

Choose a destination you can write to. Installation builds the CLI and places the executable in that destination. Uninstall removes the executable. Use the same prefix for both commands.

Run `ai4x --version` from any directory. If the install directory is outside your `PATH`, run the executable by its full path, for example `"$HOME/.local/bin/ai4x" --version`.
