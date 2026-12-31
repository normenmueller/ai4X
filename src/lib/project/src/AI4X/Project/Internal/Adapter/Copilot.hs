{-# LANGUAGE OverloadedStrings #-}

module AI4X.Project.Internal.Adapter.Copilot (render) where

import AI4X.Project.Internal.Host (Adapter, Entry (..))
import Data.ByteString.Char8 qualified as ASCII
import Data.List.NonEmpty (NonEmpty (..))
import Data.List.NonEmpty qualified as NE

-- | Use Copilot's text view for instructions. The shared reader owns status.
render :: Adapter
render entry = (".github/copilot-instructions.md", body) :| []
  where
    body = "# Copilot CLI entry\n\nUse `view` for "
      <> ASCII.intercalate ", then " (map quote (NE.toList (startup entry)))
      <> ". Wait for each result. Read the startup files only once even when both entry points are present.\n\n"
      <> guidance entry
    quote path = "`" <> ASCII.pack path <> "`"
