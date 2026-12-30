{-# OPTIONS --safe --without-K #-}
module FalseWave8MissingCitation where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Sigma using (_,_)
open import Agda.Builtin.Maybe using (nothing)
import C1NoFramingMirror as N
import C1J6Wave2Mirror as J
import WeightedBilateral as W
import WeightedD2 as D
open D using (both)
open import C1J6PartialLockMirror
falseControl : CurrentLockGuard (λ j v → ReadyFrom J.roster J.unitWeight 3 multiReadyObs j v 4)
  (lock 1 2) (N.asPrep 2 4 nothing)
falseControl _ _ _ = 3 , both refl (both multiReady (both (W.le-refl 3) (W.le-refl 4)))
