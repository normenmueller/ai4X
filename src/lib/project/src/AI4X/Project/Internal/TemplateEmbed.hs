{-# LANGUAGE OverloadedStrings #-}

-- | Build-time projection. Every input is declared to GHC. The resulting
-- executable has no Python, Git checkout or resource-directory dependency.
module AI4X.Project.Internal.TemplateEmbed (embed, seal) where

import AI4X.Core (sha256, sha256Hex)
import qualified AI4X.Project.Internal.Adapter.Codex as Codex
import qualified AI4X.Project.Internal.Adapter.Copilot as Copilot
import AI4X.Project.Internal.Host qualified as Host
import Control.Monad (unless)
import Data.ByteString (ByteString)
import qualified Data.ByteString as BS
import qualified Data.ByteString.Char8 as ASCII
import Data.List.NonEmpty (NonEmpty (..))
import Data.Text.Encoding (encodeUtf8)
import Language.Haskell.TH.Syntax (Exp, Q, addDependentFile, lift, makeRelativeToProject, runIO)
import System.Exit (ExitCode (ExitSuccess))
import System.FilePath (takeDirectory, (</>))
import System.Process (CreateProcess (std_out), StdStream (CreatePipe), proc, waitForProcess, withCreateProcess)

-- | Hash the ordered, NUL-free path and content pairs. Exclude the record
-- itself so a future updater can reproduce the baseline from the release.
seal :: ByteString -> [(FilePath, ByteString)] -> (FilePath, ByteString)
seal version files =
  ( ".ai4x/release.json",
    "{\"release\":\"" <> version <> "\",\"template\":\"sha256:" <> digest <> "\"}\n"
  )
  where
    digest = encodeUtf8 (sha256Hex (sha256 (BS.concat (map frame files))))
    frame (path, body) = ASCII.pack path <> "\0" <> body <> "\0"

embed :: Q Exp
embed = do
  script <- makeRelativeToProject "assemble.py"
  addDependentFile script
  let root = takeDirectory script </> "../../.."
  output <- runIO (assemble script)
  case BS.split 0 output of
    sources : version : entry : fields -> do
      mapM_ (addDependentFile . (root </>) . ASCII.unpack) (ASCII.lines sources)
      resources <- pairs fields
      files <- either fail pure (Host.project (Codex.render :| [Copilot.render]) entry resources)
      lift (version, seal version files, files)
    _ -> fail "incomplete bare template"
  where
    pairs [] = pure []
    pairs (name : bytes : rest) = ((ASCII.unpack name, bytes) :) <$> pairs rest
    pairs [_] = fail "missing template content"

assemble :: FilePath -> IO ByteString
assemble script =
  withCreateProcess (proc "python3" ["-I", script]) {std_out = CreatePipe} $
    \_ output _ process -> do
      bytes <- maybe (fail "missing template stream") BS.hGetContents output
      status <- waitForProcess process
      unless (status == ExitSuccess) (fail "bare template assembly failed")
      pure bytes
