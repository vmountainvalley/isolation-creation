{-# OPTIONS --safe --without-K #-}
module FalseWave5TagActorMismatch where
open import Agda.Builtin.Equality using (refl)
open import C1J6AuthBoundaryMirror
falseControl : ValidTag fixtureVerifier 9 fixturePins 0 forgedVote wrongActorTag
falseControl = validTag refl refl refl refl refl
