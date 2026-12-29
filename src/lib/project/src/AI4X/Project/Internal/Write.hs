module AI4X.Project.Internal.Write (writeProject, writeWith, Step (..)) where

import AI4X.Project.Internal.Entry
import AI4X.Project.Internal.Result
import Control.Exception (IOException, SomeAsyncException, SomeException, bracket, catch, finally, fromException, mask, throwIO, try)
import Control.Monad (foldM, forM_, unless, when)
import Data.ByteString (ByteString)
import Data.IORef (IORef, modifyIORef', newIORef, readIORef)
import Data.List.NonEmpty qualified as NE
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Maybe (isJust)
import System.Directory (listDirectory)
import System.FilePath (takeDirectory, takeFileName, (</>))
import System.IO.Error (catchIOError, isDoesNotExistError)
import System.Posix.Files (FileStatus, getFdStatus, getFileStatus, getSymbolicLinkStatus, isDirectory)
import System.Posix.IO (closeFd, dup)
import System.Posix.Types (Fd)

-- | Deterministic effect boundaries for the internal test suite.
data Step = Create FilePath | Inspect FilePath | Remove FilePath | VerifyRoot
  deriving stock (Show, Eq)

-- Only exclusive creation makes a journal entry. Nothing means creation
-- succeeded but we cannot attest the object's identity. Never remove it.
type Journal = Map FilePath (Maybe Entry)

data Root = Root
  { path :: FilePath,
    identity :: FileStatus,
    metadata :: FileStatus,
    folder :: Fd,
    step :: Step -> IO ()
  }

writeProject :: FilePath -> FileStatus -> [(FilePath, ByteString)] -> IO SpawnResult
writeProject = writeWith (const (pure ()))

writeWith :: (Step -> IO ()) -> FilePath -> FileStatus -> [(FilePath, ByteString)] -> IO SpawnResult
writeWith hook target expected files =
  bracket (try @IOException (openRoot target)) (mapM_ closeQuietly) $ \case
    Left _ -> pure (Rejected TargetCheckFailed)
    Right rootFd -> do
      checked <- try @IOException $ do
        pinned <- getFdStatus rootFd
        entries <- listDirectory target
        git <- getSymbolicLinkStatus (target </> ".git")
        let root = Root target expected git rootFd hook
        checkRoot root
        unless (sameObject expected pinned && entries == [".git"] && isDirectory git) (fail "target changed")
        pure root
      case checked of
        Left _ -> pure (Rejected TargetCheckFailed)
        Right root -> do
          journal <- newIORef Map.empty
          let closeEntries = readIORef journal >>= mapM_ (mapM_ (closeQuietly . descriptor))
          generate root journal files `finally` closeEntries

closeQuietly :: Fd -> IO ()
closeQuietly fd = catchIOError (closeFd fd) (const (pure ()))

checkRoot :: Root -> IO ()
checkRoot root = do
  current <- getFileStatus (path root)
  unless (sameObject (identity root) current) (fail "target replaced")

checkMetadata :: Root -> IO ()
checkMetadata root = do
  git <- getSymbolicLinkStatus (path root </> ".git")
  unless (sameObject (metadata root) git) (fail "Git metadata replaced")

-- Check the full chain before each effect. A symlink or a renamed parent
-- cannot redirect an *at operation outside its original directory.
checkedParent :: Root -> Journal -> FilePath -> IO Fd
checkedParent root entries name = case takeDirectory name of
  "." -> checkRoot root >> pure (folder root)
  parent -> do
    _ <- checkedParent root entries parent
    case Map.lookup parent entries of
      Just (Just entry) | isFolder entry -> do
        status <- getSymbolicLinkStatus (path root </> parent)
        reason <- inspectEntry entry status
        when (isJust reason) (fail "parent changed")
        pure (descriptor entry)
      _ -> fail "unverified parent"

generate :: Root -> IORef Journal -> [(FilePath, ByteString)] -> IO SpawnResult
generate root journal files = mask $ \restore -> do
  let create name content = do
        restore (step root (Create name))
        entries <- readIORef journal
        parent <- checkedParent root entries name
        createEntry parent (takeFileName name) content $ \entry ->
          modifyIORef' journal (Map.insert name entry)
      ensure "." = pure ()
      ensure name = do
        entries <- readIORef journal
        unless (Map.member name entries) $ do
          ensure (takeDirectory name)
          create name Nothing
      write = do
        forM_ files $ \(name, bytes) -> do
          unless (isJust (validateRelative name)) (fail "invalid template path")
          ensure (takeDirectory name)
          create name (Just bytes)
        entries <- readIORef journal
        forM_ (Map.toList entries) $ \(name, entry) -> do
          _ <- checkedParent root entries name
          status <- getSymbolicLinkStatus (path root </> name)
          result <- maybe (fail "missing identity") (`inspectEntry` status) entry
          when (isJust result) (fail "project changed during creation")
        checkRoot root
        checkMetadata root
  -- Keep a slot for rollback directory enumeration even if the next
  -- exclusive open would exceed the process file descriptor limit.
  result <- try @SomeException (bracket (dup (folder root)) closeQuietly (const write))
  case result of
    Right () -> pure ProjectCreated
    Left err -> do
      entries <- readIORef journal
      outcome <- if Map.null entries then pure NotAttempted else rollback root entries
      case fromException err :: Maybe SomeAsyncException of
        Just _ -> throwIO err
        Nothing -> pure (Failed (if isJust (fromException @IOException err) then WriteFailed else InternalError) outcome)

type Findings = Map FilePath Reason

-- A failed observation is local to this entry. Continue with siblings.
attempt :: IO a -> a -> IO a
attempt action fallback = action `catch` \(err :: SomeException) ->
  case fromException err :: Maybe SomeAsyncException of
    Just _ -> throwIO err
    Nothing -> pure fallback

rollback :: Root -> Journal -> IO Rollback
rollback root entries = do
  -- In descending path order every child precedes its parent.
  protected <- foldM clean Map.empty (Map.toDescList entries)
  rest <- attempt (step root VerifyRoot >> checkRoot root >> checkMetadata root >> scan root protected ".") $
    if Map.null protected then Map.singleton "." Unverified else protected
  pure $ case NE.nonEmpty [Remaining (RelativePath name) reason | (name, reason) <- Map.toList rest] of
    Nothing -> Complete
    Just remaining -> Incomplete remaining
  where
    clean findings (name, entry) = do
      reason <- attempt (inspect name entry) (Just Unverified)
      pure (maybe findings (\r -> Map.insert name r findings) reason)

    inspect name entry = do
      step root (Inspect name)
      _ <- checkedParent root entries name
      let location = path root </> name
      status <- catchIOError (Just <$> getSymbolicLinkStatus location) $ \err ->
        if isDoesNotExistError err then pure Nothing else ioError err
      case (entry, status) of
        (_, Nothing) -> pure Nothing
        (Nothing, _) -> pure (Just Unverified)
        (Just original, Just current) -> do
          reason <- inspectEntry original current
          case reason of
            Just problem -> pure (Just problem)
            Nothing -> do
              occupied <- if isFolder original then not . null <$> listDirectory location else pure False
              if occupied then pure (Just NotEmpty) else remove name original

    -- Recheck after the last callback and directory read. POSIX does not
    -- offer atomic compare-and-unlink, so a stable directory is required.
    remove name original = do
      allowed <- attempt (step root (Remove name) >> pure True) False
      if not allowed then pure (Just RemovalFailed) else do
        parent <- checkedParent root entries name
        change <- getSymbolicLinkStatus (path root </> name) >>= inspectEntry original
        case change of
          Just problem -> pure (Just problem)
          Nothing -> attempt (removeEntry parent (takeFileName name) original >> pure Nothing)
                             (Just RemovalFailed)

-- Include new content, even under a generated directory. Never follow links
-- or enumerate Git metadata. Failure to enumerate a child cannot mask other
-- known entries or be mistaken for a verified clean directory.
scan :: Root -> Findings -> FilePath -> IO Findings
scan root known parent = do
  let directory = path root </> parent
      visit found ".git" | parent == "." = pure found
      visit found child = do
        let name = if parent == "." then child else parent </> child
            listed = Map.insertWith (\_ old -> old) name Foreign found
            inspect = do
              status <- getSymbolicLinkStatus (path root </> name)
              if child /= ".git" && isDirectory status then scan root listed name else pure listed
        attempt inspect (Map.insert name Unverified found)
  children <- listDirectory directory
  when (parent == "." && ".git" `notElem` children) (fail "missing Git metadata")
  foldM visit known children
