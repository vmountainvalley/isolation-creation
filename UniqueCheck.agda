{-# OPTIONS --safe #-}
module UniqueCheck where
open import Data.Nat using (ℕ; _+_; _*_)
open import Data.Nat.Properties using (*-cancelˡ-≡; +-cancelˡ-≡)
open import Relation.Binary.PropositionalEquality using (_≡_; trans; sym; cong)
open import Data.Product using (_×_; _,_)
open import ArithmeticCore using (treasury; founders; allocation-total)
open import ScaleChecks using (allocation-exact-treasury)

allocation-unique : ∀ k t f → 100 * t ≡ 66 * (50 * k) → t + f ≡ 50 * k → (t ≡ treasury k) × (f ≡ founders k)
allocation-unique k t f ht hf = t-eq , f-eq
  where
  t-eq : t ≡ treasury k
  t-eq = *-cancelˡ-≡ t (treasury k) 100 (trans ht (sym (allocation-exact-treasury k)))
  f-eq : f ≡ founders k
  f-eq = +-cancelˡ-≡ (treasury k) f (founders k) (trans (cong (_+ f) (sym t-eq)) (trans hf (sym (allocation-total k))))
