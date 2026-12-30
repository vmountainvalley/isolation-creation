{-# OPTIONS --safe --without-K #-}
module FalseWave4CUnverifiedVoteAttributed where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Bool using (true; false)
open import Agda.Builtin.Sigma using (_,_)
import WeightedD2 as D
open D using (both)
import WeightedBilateral as W
open import C1J6AuthBoundaryMirror
falseControl : Creditable fixtureVerifier 9 fixturePins custodyIntact 0 forgedVote otherVoteTag
falseControl = both (validTag refl refl refl refl refl) refl
