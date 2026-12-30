{-# OPTIONS --safe --without-K #-}
module FalseWave4LockChangedCitation where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Bool using (true; false)
open import Agda.Builtin.Sigma using (_,_)
import WeightedD2 as D
open D using (both)
import WeightedBilateral as W
import C1NoFramingMirror as N
open import C1J6PartialLockMirror
falseControl : N.Justifies oldCommit newPrepare
falseControl = 2 , both refl (both (W.le-refl 2) (W.le-refl 3))
