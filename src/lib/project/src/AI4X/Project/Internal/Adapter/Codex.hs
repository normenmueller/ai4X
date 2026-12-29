module AI4X.Project.Internal.Adapter.Codex (render) where

import Data.ByteString (ByteString)

-- | Codex discovers the shared entry at the project root.
render :: ByteString -> (FilePath, ByteString)
render entry = ("AGENTS.md", entry)
