{-# OPTIONS --safe --without-K #-}
module Mutant3RemoveCertMem where
open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Maybe using (just)
open import Agda.Builtin.Nat using (Nat)
open import Agda.Builtin.List using (List)
open import Agda.Builtin.Sigma using (Σ; _,_)
import C1 as C
import C1TraceMirror as T
import C1NoFramingMirror as N
import C1J6Wave2Mirror as J
import WeightedBilateral as W
import WeightedD2 as D
open D using (Both; both)
open import C1J6PartialLockMirror

-- Mutant 3: remove ONLY (W.Member c (C.Observation.preps sub)) from C.Backing inside ReadyFrom/BackedJustifies;
-- Reachable, Included, strict view bounds, real PrepValid, and citation equality all remain intact.
ReadyFromNoCertMem : List Nat → (Nat → Nat) → Nat → C.Observation → Nat → Nat → Nat → Set
ReadyFromNoCertMem R w Q E j v targetView =
  Σ C.Observation (λ sub → Both (T.Reachable R w Q sub)
    (Both (C.Included sub E)
      (Both ({c : C.Cert} → W.Member c (C.Observation.preps sub) → W._<_ (C.Cert.view c) targetView)
        (Both ({c : C.Cert} → W.Member c (C.Observation.commits sub) → W._<_ (C.Cert.view c) targetView)
          (Σ C.Cert (λ c → Both (C.PrepValid R w Q sub c) (Both (C.Cert.value c ≡ v) (C.Cert.view c ≡ j))))))))

BackedJustifiesNoCertMem : List Nat → (Nat → Nat) → Nat → C.Observation → N.LocalVote → N.LocalVote → Set
BackedJustifiesNoCertMem R w Q E a b =
  Σ Nat (λ j → Both (N.citation b ≡ just (C.pair j (N.lvValue b)))
    (Both (ReadyFromNoCertMem R w Q E j (N.lvValue b) (N.lvView b))
      (Both (W._<_ (N.lvView a) j) (W._<_ j (N.lvView b)))))

mutant3Compiles : BackedJustifiesNoCertMem J.roster J.unitWeight 3 unbackedCitationObs oldCommit rePrepare
mutant3Compiles = 3 , both refl (both
  (unbackedCitationObs , both unbackedCitationReachable
    (both (includedReflexive unbackedCitationObs) (both (λ ()) (both (λ ())
      (unbackedCitationCert , both unbackedCitationPrepValid (both refl refl))))))
  (both (W.s≤ (W.s≤ W.z≤)) (W.le-refl 4)))
