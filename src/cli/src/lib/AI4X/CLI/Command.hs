-- | Only a validated request can reach the project operation.
module AI4X.CLI.Command (Command (..), Format (..)) where

import AI4X.Project (Rejection)

data Format = Human | Json

data Command
  = ShowOverview
  | ShowVersion
  | ShowSpawnHelp
  | ShowCompletions [String]
  | SpawnBare Format FilePath
  | BadSpawn Format (Maybe FilePath) Rejection String
