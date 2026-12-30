{-# OPTIONS --safe --without-K #-}
module FalseWave5WrongDomain where
open import Agda.Builtin.Equality using (refl)
open import Agda.Builtin.Bool using (true; false)
open import Agda.Builtin.Sigma using (_,_)
import WeightedD2 as D
open D using (both)
import WeightedBilateral as W
open import C1J6AuthBoundaryMirror
falseControl : ValidTag fixtureVerifier 8 fixturePins 0 forgedVote wrongDomainTag
falseControl = validTag refl refl refl refl refl
