{-# OPTIONS --safe #-}
module OverlapArithmetic where
open import Data.Nat using (ℕ; _+_; _*_; _≤_)
open import Data.Nat.Properties using (*-distribʳ-+; *-distribˡ-+; +-mono-≤; *-monoʳ-≤; +-cancelˡ-≤; ≤-trans; *-cancelˡ-≤; *-identityˡ; *-assoc)
open import Relation.Binary.PropositionalEquality using (_≡_; refl; trans; sym; cong; subst; subst₂)

bound : ∀ p q r n a b i → p + p ≡ q + r → p * n ≤ q * a → p * n ≤ q * b → a + b ≤ n + i → r * n ≤ q * i
bound p q r n a b i e ha hb h = +-cancelˡ-≤ (q * n) (r * n) (q * i) final
  where
  leftEq : p * n + p * n ≡ q * n + r * n
  leftEq = trans (sym (*-distribʳ-+ n p p)) (trans (cong (_* n) e) (*-distribʳ-+ n q r))
  mid : q * n + r * n ≤ q * (a + b)
  mid = subst₂ _≤_ leftEq (sym (*-distribˡ-+ q a b)) (+-mono-≤ ha hb)
  final : q * n + r * n ≤ q * n + q * i
  final = subst (q * n + r * n ≤_) (*-distribˡ-+ q n i) (≤-trans mid (*-monoʳ-≤ q h))

two-thirds-overlap : ∀ n a b i → 2 * n ≤ 3 * a → 2 * n ≤ 3 * b → a + b ≤ n + i → n ≤ 3 * i
two-thirds-overlap n a b i ha hb h = subst (_≤ 3 * i) (*-identityˡ n) (bound 2 3 1 n a b i refl ha hb h)
three-quarters-overlap : ∀ n a b i → 3 * n ≤ 4 * a → 3 * n ≤ 4 * b → a + b ≤ n + i → n ≤ 2 * i
three-quarters-overlap n a b i ha hb h = *-cancelˡ-≤ 2 (subst₂ _≤_ refl (*-assoc 2 2 i) (bound 3 4 2 n a b i refl ha hb h))
nine-tenths-overlap : ∀ n a b i → 9 * n ≤ 10 * a → 9 * n ≤ 10 * b → a + b ≤ n + i → 4 * n ≤ 5 * i
nine-tenths-overlap n a b i ha hb h = *-cancelˡ-≤ 2 (subst₂ _≤_ (*-assoc 2 4 n) (*-assoc 2 5 i) (bound 9 10 8 n a b i refl ha hb h))
