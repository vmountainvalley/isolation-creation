{-# OPTIONS --safe #-}
module FalseSmoke where
open import Agda.Builtin.Nat
open import Agda.Builtin.Equality
false-arithmetic : 2 + 3 ≡ 6
false-arithmetic = refl
