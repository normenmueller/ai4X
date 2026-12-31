{-# LANGUAGE OverloadedStrings #-}

module AI4X.Project.Internal.Adapter.Codex (render) where

import AI4X.Project.Internal.Host (Adapter, Entry (..))
import Data.ByteString.Char8 qualified as ASCII
import Data.List.NonEmpty (NonEmpty (..))

-- | Plain Markdown in the root, also visible to other hosts.
render :: Adapter
render entry = ("AGENTS.md", body) :| []
  where
    body = "# Project entry\n\n" <> guidance entry
      <> "\nFor fresh tasks only, read these files in order, one at a time.\n\n"
      <> foldMap (\path -> "- `" <> ASCII.pack path <> "`\n") (startup entry)
