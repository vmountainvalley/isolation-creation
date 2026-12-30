{-# OPTIONS --safe --without-K #-}
module FalseWave8UnbackedCitation where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Sigma using (_,_)
import C1 as C
import C1TraceMirror as T
import C1J6Wave2Mirror as J
import WeightedBilateral as W
import WeightedD2 as D
open D using (both)
open import C1J6PartialLockMirror
-- Real prepare votes satisfy PrepValid; only certificate membership fails.
falseControl : BackedJustifies J.roster J.unitWeight 3 unbackedCitationObs oldCommit rePrepare
falseControl = 3 , both refl (both
  (unbackedCitationObs , both unbackedCitationReachable
    (both (includedReflexive unbackedCitationObs) (both (λ ()) (both (λ ())
      (C.backing unbackedCitationCert W.head unbackedCitationPrepValid refl refl)))))
  (both (W.s≤ (W.s≤ W.z≤)) (W.le-refl 4)))
