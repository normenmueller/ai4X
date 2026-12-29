{-# LANGUAGE TemplateHaskell #-}

module AI4X.Project.Internal.Template (template, verify) where

import AI4X.Project.Internal.Result (Failure (TemplateUnavailable), validateRelative)
import AI4X.Project.Internal.TemplateEmbed (embed, seal)
import Data.ByteString (ByteString)
import qualified Data.ByteString as BS
import Data.Maybe (isJust)

type File = (FilePath, ByteString)

-- | Check the embedded release as a whole before creating any files.
template :: Either Failure [File]
template = verify $(embed)

verify :: (ByteString, File, [File]) -> Either Failure [File]
verify (version, record, files)
  | not (null files),
    all usable files,
    and (zipWith (<) paths (drop 1 paths)),
    record == seal version files = Right (record : files)
  | otherwise = Left TemplateUnavailable
  where
    paths = map fst files
    usable (path, body) =
      path /= fst record && isJust (validateRelative path)
        && not (BS.null body) && not (BS.elem 0 body)
