{-# OPTIONS --safe --without-K #-}
module Mutant2RemoveCommitVotesBacked where
open import Agda.Builtin.Bool using (Bool; true)
open import Agda.Builtin.Nat using (Nat)
open import Agda.Builtin.List using (List)
open import Agda.Builtin.Sigma using (Σ; _,_)
import C1 as C
import C1TraceMirror as T
import C1J6Wave2Mirror as J
import WeightedD2 as D
open D using (Both; both)
open import C1J6PartialLockMirror

-- Mutant 2: remove ONLY (CommitVotesBacked R w Q seen) from OpenReleaseEvidence inside CanReleaseFromHold;
-- CompletionVerdict, ExactHeldReconciliation, C.Valid, QuorumSane, and SingleInstanceLog remain intact.
CanReleaseNoCommitBacked : List Nat → (Nat → Nat) → Nat → Nat → ScopeVerifier →
  Nat → Nat → Nat → C.Observation → HeldEvidence → Set
CanReleaseNoCommitBacked R w Q F scope d o i seen e =
  Both (Both (Σ Bool (CompletionVerdict R w Q seen))
    (Both (ExactHeldReconciliation e) (C.Valid R w Q seen)))
    (Both (QuorumSane R w Q F) (SingleInstanceLog R w Q F scope d o i seen e))

mutant2Compiles : CanReleaseNoCommitBacked J.roster J.unitWeight 3 1 (fixtureScope bothWithStray) 9 10 9 bothWithStray goodHeldEvidence
mutant2Compiles = both (both (true , strayCompletionVerdict) (both goodReconciliation (T.reachableValid strayReachable)))
  (both standardQuorum (fixtureScopeProof bothWithStray))
