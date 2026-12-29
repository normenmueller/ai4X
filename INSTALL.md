# Install the ai4X CLI

## Homebrew preview on Apple Silicon

Use native arm64 Homebrew under `/opt/homebrew` on macOS. Check the preview's minimum macOS version with the tap maintainer. Homebrew installs GMP as a runtime dependency. The prebuilt CLI otherwise uses macOS system libraries and needs neither GHC nor Cabal. The preview is available only to authorized users of the private tap.

Follow the private distribution instructions to add the tap. Set `AI4X_TAP` to the exact `owner/tap` name shown by `brew tap`. Run these commands outside a checkout.

```sh
formula="${AI4X_TAP:?Set AI4X_TAP to owner/tap}/ai4x"
brew install "$formula"
brew test "$formula"
type -a ai4x
ai4x --version
ai4x --help
```

The first executable must be `$(brew --prefix)/bin/ai4x` linked to the installed formula. Use `brew list --versions "$formula"` to identify the preview. Different packages can both report `ai4X, v0.1, (C) 2026 nemron`. Run `brew upgrade "$formula"` when a newer preview is available and repeat the checks. To remove the preview, run `brew uninstall "$formula"` and check `brew list --versions "$formula"` again. If automatic cleanup was disabled, older versions may remain.

## Build from source

From the root of a source checkout, use GNU Make, GHC 9.10.3, Cabal 3.16.1.0 and Python 3.10 or later. The build embeds the project template from the checkout. Use `sh utl/cabal.sh build exe:ai4x` for incremental builds. The wrapper keys the build directory by the projected resources because plain Cabal can miss changes outside the package. Running `spawn` requires Git and uses the embedded files without Python or a source checkout. On a fresh Cabal setup, run `cabal update` once to fetch the package index.

| Destination | Build and install | Remove |
| --- | --- | --- |
| `/usr/local/bin/ai4x` | `make install` | `make uninstall` |
| `$HOME/.local/bin/ai4x` | `make install PREFIX="$HOME/.local"` | `make uninstall PREFIX="$HOME/.local"` |

Choose a destination you can write to. Installation builds the CLI and places the executable in that destination. Uninstall removes the executable. Use the same prefix for both commands.

To keep both installations, choose a separate prefix outside Homebrew and off your `PATH`, for example `make install PREFIX="$HOME/.local/ai4x-dev"`. Run `"$HOME/.local/ai4x-dev/bin/ai4x" --version` directly. Never use Homebrew's prefix for Make installation or removal.

## Build a preview for the tap maintainer

Use a clean checkout of the tested commit on Apple Silicon with the source toolchain above, GHCup's macOS distribution including its license files, GMP (`brew install gmp`), Xcode Command Line Tools and Python 3.10 or later. Run `make verify` as described in [CONTRIBUTING.md](CONTRIBUTING.md#before-changing-code). Agree on the next unused positive number with the maintainer. It must exceed every previous preview number, including builds in other checkouts.

```sh
python3 -B utl/package_cli.py 1
```

Replace `1` for each new build. The tool builds committed sources in isolation and writes `.ai4x/local/cli-previews/ai4x-0.1.0-preview.1.tgz` for this example. It prints the source commit, preview version, minimum macOS version and archive SHA-256. Inspect the executable identity and dependencies with `tar -xOf .ai4x/local/cli-previews/ai4x-0.1.0-preview.1.tgz preview.json`.

Keep the exact archive for testing and distribution. The tap maintainer needs the archive under `pkg/`, its SHA-256 pinned in the formula, the source commit and the matching preview version. The formula must enforce the architecture and OS requirements, depend on `gmp`, install the executable and retain the manifest and licenses. Tap changes and archive publication require separate authorization.
