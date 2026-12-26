import Lean
set_option warningAsError true

namespace Allocation
-- Counts in integer thousandths. A divisible fixed pool permits an exact split.
def treasury (k : Nat) : Nat := 33*k
def founders (k : Nat) : Nat := 17*k

theorem allocation_total (k : Nat) :
    treasury k + founders k = 50*k := by
  unfold treasury founders
  omega

theorem allocation_exact_treasury (k : Nat) :
    100*treasury k = 66*(50*k) := by
  unfold treasury
  omega

theorem allocation_exact_founders (k : Nat) :
    100*founders k = 34*(50*k) := by
  unfold founders
  omega

theorem allocation_unique (k t f : Nat)
    (ht : 100*t = 66*(50*k)) (hf : t+f = 50*k) :
    t = treasury k ∧ f = founders k := by
  unfold treasury founders
  omega

theorem transfer_conserves (a b x : Nat) (h : x ≤ a) :
    (a-x)+(b+x)=a+b := by omega

theorem fee_partition (gross fee : Nat) (h : fee ≤ gross) :
    gross-fee+fee=gross := by omega

theorem reservation_partition (old reserve x : Nat) (h : x ≤ old) :
    (old-x)+(reserve+x)=old+reserve := by omega

theorem reservation_roundtrip (old reserve x : Nat) (h : x ≤ old) :
    (old-x)+x=old ∧ (reserve+x)-x=reserve := by omega

theorem exact_pool_granularity (pool t : Nat)
    (h : 100*t = 66*pool) : pool % 50 = 0 := by omega

#print axioms exact_pool_granularity
#print axioms allocation_total
#print axioms allocation_exact_treasury
#print axioms allocation_exact_founders
#print axioms allocation_unique
#print axioms transfer_conserves
#print axioms fee_partition
#print axioms reservation_partition
#print axioms reservation_roundtrip
end Allocation
