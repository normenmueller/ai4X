{-# LANGUAGE OverloadedStrings #-}

module AI4X.Project.Internal.Adapter.Codex (assets, render) where

import AI4X.Project.Internal.Host (Adapter, Entry (..))
import Data.ByteString.Char8 qualified as ASCII
import Data.ByteString (ByteString)
import Data.List.NonEmpty (NonEmpty (..))

assets :: [FilePath]
assets = [".codex/config.toml", ".codex/hooks.json", ".codex/delegate.py"]

-- | Plain root entry shared by Codex and Copilot CLI.
render :: [(FilePath, ByteString)] -> Adapter
render static entry = ("AGENTS.md", body) :| static
  where
    body = "# Project entry\n\n" <> guidance entry
      <> "\nThe reader supplies these startup texts in order. Never open them separately.\n\n"
      <> foldMap (\path -> "- `" <> ASCII.pack path <> "`\n") (startup entry)
