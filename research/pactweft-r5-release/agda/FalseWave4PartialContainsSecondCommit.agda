{-# OPTIONS --safe --without-K #-}
module FalseWave4PartialContainsSecondCommit where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Bool using (false)
open import Agda.Builtin.Sigma using (_,_)
import C1 as C
import C1TraceMirror as T
import C1J6Wave2Mirror as J
import WeightedD2 as D
open D using (both)
open import C1J6PartialLockMirror
falseControl : CanReleaseFromHold J.roster J.unitWeight 3 1 (fixtureScope J.aDone) 9 10 9 J.aDone goodHeldEvidence
falseControl = both (both (false , both (J.aDone , both aDoneReachable (includedReflexive J.aDone))
  (λ whole reach inc → both (λ ()) (λ _ → refl)))
  (both goodReconciliation (both (T.reachableValid aDoneReachable) aDoneBacked))) (both standardQuorum (fixtureScopeProof J.aDone))
