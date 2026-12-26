{-# OPTIONS --safe #-}
module ArithmeticCore where
open import Data.Nat using (ℕ; zero; suc; _+_; _*_; _∸_; _≤_; z≤n; s≤s)
open import Data.Nat.Properties using (m∸n+n≡m; m+n∸n≡m; +-assoc; +-comm; *-cancelˡ-≡; *-distribʳ-+; *-assoc; +-cancelˡ-≡)
open import Data.Nat.DivMod using (_/_)
open import Data.List using (List; []; _∷_)
open import Data.Product using (_×_; _,_)
open import Relation.Binary.PropositionalEquality using (_≡_; refl; trans; sym; cong)

twoThirds : ℕ → ℕ
twoThirds n = (2 * n + 2) / 3
threeQuarters : ℕ → ℕ
threeQuarters n = (3 * n + 3) / 4
nineTenths : ℕ → ℕ
nineTenths n = (9 * n + 9) / 10

two-thirds-table : (twoThirds 3 ∷ twoThirds 4 ∷ twoThirds 5 ∷ twoThirds 6 ∷ twoThirds 7 ∷ []) ≡ (2 ∷ 3 ∷ 4 ∷ 4 ∷ 5 ∷ [])
two-thirds-table = refl
three-quarters-table : (threeQuarters 3 ∷ threeQuarters 4 ∷ threeQuarters 5 ∷ threeQuarters 6 ∷ threeQuarters 7 ∷ []) ≡ (3 ∷ 3 ∷ 4 ∷ 5 ∷ 6 ∷ [])
three-quarters-table = refl
nine-tenths-unanimous-small : ∀ n → 1 ≤ n → n ≤ 7 → nineTenths n ≡ n
nine-tenths-unanimous-small 0 () _
nine-tenths-unanimous-small 1 _ _ = refl
nine-tenths-unanimous-small 2 _ _ = refl
nine-tenths-unanimous-small 3 _ _ = refl
nine-tenths-unanimous-small 4 _ _ = refl
nine-tenths-unanimous-small 5 _ _ = refl
nine-tenths-unanimous-small 6 _ _ = refl
nine-tenths-unanimous-small 7 _ _ = refl
nine-tenths-unanimous-small (suc (suc (suc (suc (suc (suc (suc (suc n)))))))) _ (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s ())))))))

treasury : ℕ → ℕ
treasury k = 33 * k
founders : ℕ → ℕ
founders k = 17 * k

allocation-total : ∀ k → treasury k + founders k ≡ 50 * k
allocation-total k = sym (*-distribʳ-+ k 33 17)
transfer-conserves : ∀ a b x → x ≤ a → (a ∸ x) + (b + x) ≡ a + b
transfer-conserves a b x h = trans (cong ((a ∸ x) +_) (+-comm b x)) (trans (sym (+-assoc (a ∸ x) x b)) (cong (_+ b) (m∸n+n≡m h)))
fee-partition : ∀ gross fee → fee ≤ gross → gross ∸ fee + fee ≡ gross
fee-partition gross fee h = m∸n+n≡m h
reservation-partition : ∀ old reserve x → x ≤ old → (old ∸ x) + (reserve + x) ≡ old + reserve
reservation-partition = transfer-conserves
reservation-roundtrip : ∀ old reserve x → x ≤ old → ((old ∸ x) + x ≡ old) × ((reserve + x) ∸ x ≡ reserve)
reservation-roundtrip old reserve x h = m∸n+n≡m h , m+n∸n≡m reserve x
