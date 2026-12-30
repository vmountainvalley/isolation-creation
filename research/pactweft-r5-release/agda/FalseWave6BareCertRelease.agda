{-# OPTIONS --safe --without-K #-}
module FalseWave6BareCertRelease where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Bool using (true)
open import Agda.Builtin.Sigma using (_,_)
import C1 as C
import C1J6Wave2Mirror as J
import WeightedD2 as D
open D using (both)
import WeightedBilateral as W
open W using (head; tail)
open import C1J6PartialLockMirror

-- Only the commit-vote membership in Valid fails; all other fields are inhabited.
falseControl : CanReleaseFromHold J.roster J.unitWeight 3 1 (fixtureScope voteClauseObs) 9 10 9 voteClauseObs goodHeldEvidence
falseControl = both (both (true , voteClauseVerdict) (both goodReconciliation
  (both (C.valid voteClausePreps
    (λ { head → C.commitValid J.bSubset (W.le-refl 3)
      (λ { D.here → head ; (D.there D.here) → head ; (D.there (D.there D.here)) → head ; (D.there (D.there (D.there ()))) })
      (C.backing J.certB head (voteClausePreps head) refl refl)
    ; (tail head) → C.commitValid J.aSubset (W.le-refl 3)
      (λ { D.here → head ; (D.there D.here) → head ; (D.there (D.there D.here)) → head ; (D.there (D.there (D.there ()))) })
      (C.backing J.certA (tail head) (voteClausePreps (tail head)) refl refl)
    ; (tail (tail ())) }) voteClauseClosure) voteClauseBacked)))
  (both standardQuorum (fixtureScopeProof voteClauseObs))
