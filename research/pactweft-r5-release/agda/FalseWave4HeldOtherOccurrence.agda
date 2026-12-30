{-# OPTIONS --safe --without-K #-}
module FalseWave4HeldOtherOccurrence where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Bool using (true; false)
open import Agda.Builtin.Sigma using (_,_)
import WeightedD2 as D
open D using (both)
import WeightedBilateral as W
import C1J6Wave2Mirror as J
open import C1J6PartialLockMirror
falseControl : CanReleaseFromHold J.roster J.unitWeight 3 1 (fixtureScope J.bothDone) 9 10 9 J.bothDone (heldEvidence 1 2 0 1 true true 9 10 9 9 10 9)
falseControl = both (both (true , bothCompletionVerdict) (both (both refl (both (λ ()) (both refl refl))) (D.Both.snd (D.Both.snd fullConflictOpenEvidence)))) (both standardQuorum (fixtureScopeProof J.bothDone))
