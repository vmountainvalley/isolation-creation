{-# OPTIONS --safe --without-K #-}
module Mutant1RemoveValid where
open import Agda.Builtin.Bool using (Bool; true)
open import Agda.Builtin.Nat using (Nat)
open import Agda.Builtin.List using (List)
open import Agda.Builtin.Sigma using (Σ; _,_)
import C1 as C
import C1J6Wave2Mirror as J
import WeightedD2 as D
open D using (Both; both)
open import C1J6PartialLockMirror

-- Mutant 1: remove ONLY (C.Valid R w Q seen) from OpenReleaseEvidence inside CanReleaseFromHold;
-- CompletionVerdict, ExactHeldReconciliation, CommitVotesBacked, QuorumSane, and SingleInstanceLog remain intact.
CanReleaseNoValid : List Nat → (Nat → Nat) → Nat → Nat → ScopeVerifier →
  Nat → Nat → Nat → C.Observation → HeldEvidence → Set
CanReleaseNoValid R w Q F scope d o i seen e =
  Both (Both (Σ Bool (CompletionVerdict R w Q seen))
    (Both (ExactHeldReconciliation e) (CommitVotesBacked R w Q seen)))
    (Both (QuorumSane R w Q F) (SingleInstanceLog R w Q F scope d o i seen e))

mutant1Compiles : CanReleaseNoValid J.roster J.unitWeight 3 1 (fixtureScope voteClauseObs) 9 10 9 voteClauseObs goodHeldEvidence
mutant1Compiles = both (both (true , voteClauseVerdict) (both goodReconciliation voteClauseBacked))
  (both standardQuorum (fixtureScopeProof voteClauseObs))
