module Main (main) where

import AI4X.Project.Internal.Result (validateRelative)
import Control.Monad (unless)
import Data.Maybe (isNothing)
import qualified Effects
import qualified TemplateTest

main :: IO ()
main = do
  unless (all (isNothing . validateRelative)
    ["", ".", "..", "/abs", "a//b", "a/", "a/../b", ".git", ".Git/config", "a\0b"]) $
    fail "unsafe generated path"
  TemplateTest.tests
  Effects.tests
