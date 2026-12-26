{-# OPTIONS --safe #-}
module ScaleChecks where
open import Data.Nat using (ℕ; _*_)
open import Data.Nat.Properties using (*-assoc)
open import Relation.Binary.PropositionalEquality using (_≡_; refl; trans; sym; cong)
open import ArithmeticCore using (treasury; founders)

scale : ∀ a b c d k → a * b ≡ c * d → a * (b * k) ≡ c * (d * k)
scale a b c d k h = trans (sym (*-assoc a b k)) (trans (cong (_* k) h) (*-assoc c d k))

allocation-exact-treasury : ∀ k → 100 * treasury k ≡ 66 * (50 * k)
allocation-exact-treasury k = scale 100 33 66 50 k refl
allocation-exact-founders : ∀ k → 100 * founders k ≡ 34 * (50 * k)
allocation-exact-founders k = scale 100 17 34 50 k refl
