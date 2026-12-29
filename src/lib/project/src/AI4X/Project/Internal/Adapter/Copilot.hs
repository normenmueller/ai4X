module AI4X.Project.Internal.Adapter.Copilot (render) where

import Data.ByteString (ByteString)

-- | Copilot reads repository instructions under .github.
render :: ByteString -> (FilePath, ByteString)
render entry = (".github/copilot-instructions.md", entry)
