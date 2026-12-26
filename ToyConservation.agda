{-# OPTIONS --safe #-}
module ToyConservation where
open import Data.Nat using (ℕ; _+_; _*_; _∸_; _≤_)
open import Data.Nat.Properties using (m∸n+n≡m; ≤-reflexive; *-distribʳ-+; +-identityʳ; +-identityˡ; +-comm)
open import Data.Nat.Tactic.RingSolver using (solve-∀)
open import Data.List.Base using (_∷_; [])
open import Relation.Binary.PropositionalEquality using (_≡_; refl; trans; sym; cong)

record Balances : Set where
  constructor bal
  field
    a b reserved treasury commonPot frozen unallocated : ℕ
open Balances

total : Balances → ℕ
total (bal a b r t c f u) = a + b + r + t + c + f + u

data Move : Balances → Balances → Set where
  direct : ∀ a b r t c f u x → x ≤ a → Move (bal a b r t c f u) (bal (a ∸ x) (b + x) r t c f u)
  reserve : ∀ a b r t c f u x → x ≤ a → Move (bal a b r t c f u) (bal (a ∸ x) b (r + x) t c f u)
  refund : ∀ a b r t c f u x → x ≤ r → Move (bal a b r t c f u) (bal (a + x) b (r ∸ x) t c f u)
  treasuryPay : ∀ a b r t c f u x → x ≤ t → Move (bal a b r t c f u) (bal a (b + x) r (t ∸ x) c f u)
  potShare : ∀ a b r t c f u x → x ≤ c → Move (bal a b r t c f u) (bal (a + x) b r t (c ∸ x) f u)
  freeze : ∀ a b r t c f u x → x ≤ a → Move (bal a b r t c f u) (bal (a ∸ x) b r t c (f + x) u)
  existingObligation : ∀ a b r t c f u x → x ≤ f → Move (bal a b r t c f u) (bal a (b + x) r t c (f ∸ x) u)
  returnUnused : ∀ a b r t c f u x → x ≤ a → Move (bal a b r t c f u) (bal (a ∸ x) b r t c f (u + x))
  settle : ∀ a b r t c f u x g → x ≤ r → g ≤ x → Move (bal a b r t c f u) (bal a (b + (x ∸ g)) (r ∸ x) t (c + g) f u)

step-conserves : ∀ {s v} → Move s v → total v ≡ total s
step-conserves (direct a b r t c f u x h) = trans rearrange (cong (λ z → total (bal z b r t c f u)) (m∸n+n≡m h))
  where
  swap-lemma : ∀ z b r t c f u x → z + (b + x) + r + t + c + f + u ≡ (z + x) + b + r + t + c + f + u
  swap-lemma = solve-∀
  rearrange : (a ∸ x) + (b + x) + r + t + c + f + u ≡ ((a ∸ x) + x) + b + r + t + c + f + u
  rearrange = swap-lemma (a ∸ x) b r t c f u x
step-conserves (reserve a b r t c f u x h) = trans rearrange (cong (λ z → total (bal z b r t c f u)) (m∸n+n≡m h))
  where
  swap-lemma : ∀ z b r t c f u x → z + b + (r + x) + t + c + f + u ≡ (z + x) + b + r + t + c + f + u
  swap-lemma = solve-∀
  rearrange : (a ∸ x) + b + (r + x) + t + c + f + u ≡ ((a ∸ x) + x) + b + r + t + c + f + u
  rearrange = swap-lemma (a ∸ x) b r t c f u x
step-conserves (refund a b r t c f u x h) = trans rearrange (cong (λ z → total (bal a b z t c f u)) (m∸n+n≡m h))
  where
  swap-lemma : ∀ a b z t c f u x → (a + x) + b + z + t + c + f + u ≡ a + b + (z + x) + t + c + f + u
  swap-lemma = solve-∀
  rearrange : (a + x) + b + (r ∸ x) + t + c + f + u ≡ a + b + ((r ∸ x) + x) + t + c + f + u
  rearrange = swap-lemma a b (r ∸ x) t c f u x
step-conserves (treasuryPay a b r t c f u x h) = trans rearrange (cong (λ z → total (bal a b r z c f u)) (m∸n+n≡m h))
  where
  swap-lemma : ∀ a b r z c f u x → a + (b + x) + r + z + c + f + u ≡ a + b + r + (z + x) + c + f + u
  swap-lemma = solve-∀
  rearrange : a + (b + x) + r + (t ∸ x) + c + f + u ≡ a + b + r + ((t ∸ x) + x) + c + f + u
  rearrange = swap-lemma a b r (t ∸ x) c f u x
step-conserves (potShare a b r t c f u x h) = trans rearrange (cong (λ z → total (bal a b r t z f u)) (m∸n+n≡m h))
  where
  swap-lemma : ∀ a b r t z f u x → (a + x) + b + r + t + z + f + u ≡ a + b + r + t + (z + x) + f + u
  swap-lemma = solve-∀
  rearrange : (a + x) + b + r + t + (c ∸ x) + f + u ≡ a + b + r + t + ((c ∸ x) + x) + f + u
  rearrange = swap-lemma a b r t (c ∸ x) f u x
step-conserves (freeze a b r t c f u x h) = trans rearrange (cong (λ z → total (bal z b r t c f u)) (m∸n+n≡m h))
  where
  swap-lemma : ∀ z b r t c f u x → z + b + r + t + c + (f + x) + u ≡ (z + x) + b + r + t + c + f + u
  swap-lemma = solve-∀
  rearrange : (a ∸ x) + b + r + t + c + (f + x) + u ≡ ((a ∸ x) + x) + b + r + t + c + f + u
  rearrange = swap-lemma (a ∸ x) b r t c f u x
step-conserves (existingObligation a b r t c f u x h) = trans rearrange (cong (λ z → total (bal a b r t c z u)) (m∸n+n≡m h))
  where
  swap-lemma : ∀ a b r t c z u x → a + (b + x) + r + t + c + z + u ≡ a + b + r + t + c + (z + x) + u
  swap-lemma = solve-∀
  rearrange : a + (b + x) + r + t + c + (f ∸ x) + u ≡ a + b + r + t + c + ((f ∸ x) + x) + u
  rearrange = swap-lemma a b r t c (f ∸ x) u x
step-conserves (returnUnused a b r t c f u x h) = trans rearrange (cong (λ z → total (bal z b r t c f u)) (m∸n+n≡m h))
  where
  swap-lemma : ∀ z b r t c f u x → z + b + r + t + c + f + (u + x) ≡ (z + x) + b + r + t + c + f + u
  swap-lemma = solve-∀
  rearrange : (a ∸ x) + b + r + t + c + f + (u + x) ≡ ((a ∸ x) + x) + b + r + t + c + f + u
  rearrange = swap-lemma (a ∸ x) b r t c f u x
step-conserves (settle a b r t c f u x g h hg) = trans rearrange (cong (λ z → total (bal a b z t c f u)) (trans (cong ((r ∸ x) +_) (m∸n+n≡m hg)) (m∸n+n≡m h)))
  where
  swap-lemma : ∀ a b z t c f u w g → a + (b + w) + z + t + (c + g) + f + u ≡ a + b + (z + (w + g)) + t + c + f + u
  swap-lemma = solve-∀
  rearrange : a + (b + (x ∸ g)) + (r ∸ x) + t + (c + g) + f + u ≡ a + b + ((r ∸ x) + ((x ∸ g) + g)) + t + c + f + u
  rearrange = swap-lemma a b (r ∸ x) t c f u (x ∸ g) g

data Trace : Balances → Balances → Set where
  empty : ∀ s → Trace s s
  extend : ∀ {a b c} → Trace a b → Move b c → Trace a c

trace-conserves : ∀ {a b} → Trace a b → total b ≡ total a
trace-conserves (empty s) = refl
trace-conserves (extend ht hm) = trans (step-conserves hm) (trace-conserves ht)
trace-no-supply-increase : ∀ {a b} → Trace a b → total b ≤ total a
trace-no-supply-increase h = ≤-reflexive (trace-conserves h)
trace-no-supply-decrease : ∀ {a b} → Trace a b → total a ≤ total b
trace-no-supply-decrease h = ≤-reflexive (sym (trace-conserves h))

initial : ℕ → Balances
initial k = bal (17 * k) 0 0 (33 * k) 0 0 0

initial-total : ∀ k → total (initial k) ≡ 50 * k
initial-total k = trans rearrange (trans (+-comm (17 * k) (33 * k)) (sym (*-distribʳ-+ k 33 17)))
  where
  swap-lemma : ∀ a b → a + 0 + 0 + b + 0 + 0 + 0 ≡ a + b
  swap-lemma = solve-∀
  rearrange : total (initial k) ≡ (17 * k) + (33 * k)
  rearrange = swap-lemma (17 * k) (33 * k)

arbitrary-trace-fixed-pool : ∀ k {s} → Trace (initial k) s → total s ≡ 50 * k
arbitrary-trace-fixed-pool k h = trans (trace-conserves h) (initial-total k)
