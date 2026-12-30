{-# OPTIONS --safe --without-K #-}
module FalseWave7StrayUnbackedCommit where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Bool using (true)
open import Agda.Builtin.Sigma using (_,_)
import C1 as C
import C1TraceMirror as T
import C1J6Wave2Mirror as J
import WeightedD2 as D
open D using (both)
import WeightedBilateral as W
open W using (head; tail)
open import C1J6PartialLockMirror
falseControl : CanReleaseFromHold J.roster J.unitWeight 3 1 (fixtureScope bothWithStray) 9 10 9 bothWithStray goodHeldEvidence
falseControl = both (both (true , strayCompletionVerdict) (both goodReconciliation
  (both (T.reachableValid strayReachable)
    (λ { .0 .1 .1 head → C.backing J.certA (tail head)
      (C.Valid.allPreps (T.reachableValid strayReachable) (tail head)) refl refl
    ; p v r (tail m) → T.backingLift (T.incVote J.bothDone (C.commit 0 1 1)) (bothBacked p v r m) })))) (both standardQuorum (fixtureScopeProof bothWithStray))
