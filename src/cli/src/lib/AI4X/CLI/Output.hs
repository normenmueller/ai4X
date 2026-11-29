-- | Human-readable output for the command overview and release version.
module AI4X.CLI.Output (overview, versionLine) where

import Data.Version (showVersion)
import Paths_ai4x_cli (version)

versionLine :: String
versionLine = "ai4X, v" ++ showVersion version ++ ", (C) 2026 nemron"

overview :: String
overview =
  unlines
    [ "ai4X - AI for Everything",
      "",
      "Usage: ai4x <command> [options]",
      "",
      "Commands:",
      "  init      Start a new project with an agent",
      "  inject    Add an agent to an existing project",
      "",
      "Options:",
      "  --help       Show this help",
      "  --version    Show version information"
    ]
