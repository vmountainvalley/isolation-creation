{-# OPTIONS --safe #-}
module Smoke where
open import Agda.Builtin.Nat
open import Agda.Builtin.Equality
arithmetic-smoke : 2 + 3 ≡ 5
arithmetic-smoke = refl
