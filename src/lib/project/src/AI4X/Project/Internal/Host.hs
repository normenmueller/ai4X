-- | The port for projecting a shared project entry at build time.
-- Adapters have no access to the target, role decisions or live work.
module AI4X.Project.Internal.Host (Adapter, Entry (..), project) where

import AI4X.Project.Internal.Result (validateRelative)
import Control.Monad (unless, when)
import Data.ByteString (ByteString)
import Data.ByteString qualified as BS
import Data.Char (isAscii, toLower)
import Data.List (sortOn)
import Data.List.NonEmpty (NonEmpty (..))
import Data.List.NonEmpty qualified as NE
import Data.Maybe (isNothing)
import Data.Set qualified as Set
import System.FilePath.Posix (splitDirectories, takeDirectory)

type File = (FilePath, ByteString)

-- | Ordered inputs and the common loading instructions for every host.
data Entry = Entry
  { startup :: NonEmpty FilePath,
    guidance :: ByteString
  }

-- | Each statically selected adapter contributes at least one file.
type Adapter = Entry -> NonEmpty File

-- | Reject broken routes and competing owners before sealing the template.
-- Include the future release record when checking file/directory conflicts.
project :: NonEmpty Adapter -> ByteString -> [File] -> Either String [File]
project adapters instructions resources = do
  let paths = ".ai4x/BEHAVIOR.md" :| [".ai4x/CONTEXT.md", ".ai4x/TEAM.md"]
      entry = Entry paths instructions
      outputs = NE.toList (adapters >>= ($ entry))
      files = outputs <> resources
      names = ".ai4x/release.json" : map fst files
      directories = Set.toList (Set.fromList (concatMap parents names))
      -- Compare spellings across files and directories on case-insensitive volumes.
      pathsToCreate = names <> directories
  mapM_ (requireResource (Set.fromList (map fst resources))) (".ai4x/utl/status.py" : NE.toList paths)
  mapM_ checkOutput outputs
  when (Set.size (Set.fromList (map lower pathsToCreate)) /= length pathsToCreate) $
    Left "conflicting template paths"
  pure (sortOn fst files)
  where
    lower = map toLower
    requireResource names path = unless (Set.member path names) (Left ("missing entry input " <> path))
    checkOutput (path, body)
      | isNothing (validateRelative path) || not (all isAscii path) ||
        '\\' `elem` path || take 1 (splitDirectories (lower path)) == [".ai4x"] =
          Left ("invalid host path " <> path)
      | BS.null body || BS.elem 0 body = Left ("invalid host content " <> path)
      | otherwise = Right ()
    parents path
      | parent == takeDirectory parent = []
      | otherwise = parent : parents parent
      where parent = takeDirectory path
