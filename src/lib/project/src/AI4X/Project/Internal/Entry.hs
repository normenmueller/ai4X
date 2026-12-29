{-# LANGUAGE CApiFFI #-}

-- | The writer owns open descriptors until success or rollback. Pinning the
-- original objects prevents inode reuse even after unlink and replacement
-- with identical bytes. Resolve mutations relative to a pinned parent.
module AI4X.Project.Internal.Entry
  ( Entry, descriptor, sameObject, isFolder, createEntry, inspectEntry, removeEntry, openRoot,
  ) where

import AI4X.Project.Internal.Result (Reason (..))
import Control.Exception (onException)
import Control.Monad (unless, void)
import Data.ByteString (ByteString)
import Data.ByteString qualified as BS
import Data.Maybe (isNothing)
import Foreign.C.Error (throwErrnoIfMinus1_)
import Foreign.C.String (CString)
import Foreign.C.Types (CInt (..))
import GHC.Foreign (withCString)
import GHC.IO.Encoding (getFileSystemEncoding)
import System.IO (SeekMode (AbsoluteSeek))
import System.Posix.Files
  ( FileStatus, deviceID, fileGroup, fileID, fileMode, fileOwner, fileSize,
    getFdStatus, linkCount, modificationTimeHiRes, statusChangeTimeHiRes,
  )
import System.Posix.IO
  ( OpenFileFlags (..), OpenMode (..), closeFd, defaultFileFlags, dup, fdSeek, openFd, openFdAt,
  )
import System.Posix.IO.ByteString (fdRead, fdWrite)
import System.Posix.Types (CMode (..), Fd (..))
import System.Posix.Unistd (fileSynchronise)

-- unix supplies openFdAt but lacks mkdirat and unlinkat. Both take a single
-- validated component, never an unchecked path from the command line.
foreign import capi unsafe "sys/stat.h mkdirat" mkdirAt :: Fd -> CString -> CMode -> IO CInt
foreign import capi unsafe "unistd.h unlinkat" unlinkAt :: Fd -> CString -> CInt -> IO CInt
foreign import capi "fcntl.h value AT_REMOVEDIR" removeDir :: CInt

atName :: FilePath -> (CString -> IO CInt) -> IO ()
atName name action = do
  encoding <- getFileSystemEncoding
  withCString encoding name $ \s -> throwErrnoIfMinus1_ name (action s)

data Entry = Entry
  { descriptor :: Fd,
    snapshot :: FileStatus,
    written :: Maybe ByteString
  }

isFolder :: Entry -> Bool
isFolder = isNothing . written

sameObject :: FileStatus -> FileStatus -> Bool
sameObject a b = deviceID a == deviceID b && fileID a == fileID b

openRoot :: FilePath -> IO Fd
openRoot path = openFd path ReadOnly defaultFileFlags {directory = True, cloexec = True}

-- | Register immediately after exclusive creation, then after each successful
-- write so even a short write followed by ENOSPC has a known prefix.
createEntry :: Fd -> FilePath -> Maybe ByteString -> (Maybe Entry -> IO ()) -> IO ()
createEntry parent name bytes record = do
  let flags = defaultFileFlags {nofollow = True, cloexec = True}
      here = openFdAt (Just parent) name
  fd <- case bytes of
    Nothing -> do
      -- Avoid creating an unidentifiable directory at the descriptor limit.
      dup parent >>= closeFd
      atName name (\s -> mkdirAt parent s 0o777)
      record Nothing
      here ReadOnly flags {directory = True}
    Just _ -> here ReadWrite flags {creat = Just 0o666, exclusive = True}
  let remember content = do
        status <- getFdStatus fd
        record (Just (Entry fd status content))
      writeAll source offset
        | offset == BS.length source = fileSynchronise fd
        | otherwise = do
            count <- fdWrite fd (BS.drop offset source)
            unless (count > 0) (fail "zero-byte write")
            let end = offset + fromIntegral count
            remember (Just (BS.take end source))
            writeAll source end
  (record Nothing >> remember (BS.empty <$ bytes)) `onException` closeFd fd
  mapM_ (\source -> writeAll source 0) bytes

-- | Only the original object with unchanged attributes and bytes qualifies.
-- Directory size and times change as we create or remove children.
inspectEntry :: Entry -> FileStatus -> IO (Maybe Reason)
inspectEntry entry observed
  | not (sameObject original observed) = pure (Just Foreign)
  | attributes original /= attributes observed = pure (Just Modified)
  | otherwise = case written entry of
      Nothing -> pure Nothing
      Just expected
        | version original /= version observed || fileSize observed /= fromIntegral (BS.length expected) ->
            pure (Just Modified)
        | BS.null expected -> pure Nothing
        | otherwise -> do
            void (fdSeek fd AbsoluteSeek 0)
            actual <- fdRead fd (fromIntegral (BS.length expected))
            pure (if actual == expected then Nothing else Just Modified)
  where
    original = snapshot entry
    fd = descriptor entry
    attributes s = (fileMode s, fileOwner s, fileGroup s)
    version s = (linkCount s, modificationTimeHiRes s, statusChangeTimeHiRes s)

removeEntry :: Fd -> FilePath -> Entry -> IO ()
removeEntry parent name entry =
  atName name (\s -> unlinkAt parent s (if isFolder entry then removeDir else 0))
