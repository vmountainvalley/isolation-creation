{-# OPTIONS --safe --without-K #-}
module FalseWave6InventedPriorLock where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Sigma using (_,_)
import WeightedD2 as D
open D using (both)
import WeightedBilateral as W
open W using (head; tail; s≤; z≤)
open import C1J6PartialLockMirror
falseControl : DerivedPriorLock inventedPrior multiCommitHistory
falseControl head _ = secondCommit , both (both (earlierHead head) (both (s≤ (s≤ z≤)) refl))
  (both refl (both refl (λ hc → maximumTail (earlierTailOfUniqueHead (D.Both.fst hc) (λ { (tail (tail ())) })))))
falseControl (tail head) ()
falseControl (tail (tail head)) ()
falseControl (tail (tail (tail ()))) _
