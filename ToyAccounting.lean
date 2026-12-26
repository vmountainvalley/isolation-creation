import Lean
set_option warningAsError true

namespace ToyAccounting
-- Abstract buckets in one fixed, non-monetary pool. Not the actual ledger,
-- record format, authority, identity, mint, or network protocol.
structure Balances where
  a : Nat
  b : Nat
  reserved : Nat
  treasury : Nat
  commonPot : Nat
  frozen : Nat
  unallocated : Nat

def total (s : Balances) : Nat :=
  s.a+s.b+s.reserved+s.treasury+s.commonPot+s.frozen+s.unallocated

-- Preconditions describe already-admitted abstract accounting movements.
-- They do not establish that a real receipt, authority or contract is valid.
inductive Move : Balances → Balances → Prop where
  | direct (s : Balances) (x : Nat) (h : x ≤ s.a) :
      Move s {s with a := s.a-x, b := s.b+x}
  | reserve (s : Balances) (x : Nat) (h : x ≤ s.a) :
      Move s {s with a := s.a-x, reserved := s.reserved+x}
  | refund (s : Balances) (x : Nat) (h : x ≤ s.reserved) :
      Move s {s with a := s.a+x, reserved := s.reserved-x}
  | settle (s : Balances) (x f : Nat) (h : x ≤ s.reserved) (hf : f ≤ x) :
      Move s {s with reserved := s.reserved-x, b := s.b+(x-f), commonPot := s.commonPot+f}
  | treasuryPay (s : Balances) (x : Nat) (h : x ≤ s.treasury) :
      Move s {s with treasury := s.treasury-x, b := s.b+x}
  | potShare (s : Balances) (x : Nat) (h : x ≤ s.commonPot) :
      Move s {s with commonPot := s.commonPot-x, a := s.a+x}
  | freeze (s : Balances) (x : Nat) (h : x ≤ s.a) :
      Move s {s with a := s.a-x, frozen := s.frozen+x}
  | existingObligation (s : Balances) (x : Nat) (h : x ≤ s.frozen) :
      Move s {s with frozen := s.frozen-x, b := s.b+x}
  | returnUnused (s : Balances) (x : Nat) (h : x ≤ s.a) :
      Move s {s with a := s.a-x, unallocated := s.unallocated+x}

theorem step_conserves {a b : Balances} (h : Move a b) :
    total b = total a := by
  cases h <;> simp [total] <;> omega

inductive Trace : Balances → Balances → Prop where
  | refl (s : Balances) : Trace s s
  | extend {a b c : Balances} : Trace a b → Move b c → Trace a c

theorem trace_conserves {a b : Balances} (h : Trace a b) :
    total b = total a := by
  induction h with
  | refl => rfl
  | extend ht hm ih => exact (step_conserves hm).trans ih

theorem trace_no_supply_increase {a b : Balances} (h : Trace a b) :
    total b ≤ total a := by
  rw [trace_conserves h]
  exact Nat.le_refl _

theorem trace_no_supply_decrease {a b : Balances} (h : Trace a b) :
    total a ≤ total b := by
  rw [trace_conserves h]
  exact Nat.le_refl _

def initial (k : Nat) : Balances := ⟨17*k,0,0,33*k,0,0,0⟩

theorem initial_total (k : Nat) : total (initial k) = 50*k := by
  simp [total, initial]
  omega

theorem arbitrary_trace_fixed_pool (k : Nat) {s : Balances}
    (h : Trace (initial k) s) : total s = 50*k := by
  exact (trace_conserves h).trans (initial_total k)

#print axioms initial_total
#print axioms arbitrary_trace_fixed_pool
#print axioms step_conserves
#print axioms trace_conserves
#print axioms trace_no_supply_increase
#print axioms trace_no_supply_decrease
end ToyAccounting
