import Lean
set_option warningAsError true

namespace Arithmetic

def twoThirds (n : Nat) : Nat := (2*n + 2)/3
def threeQuarters (n : Nat) : Nat := (3*n + 3)/4
def nineTenths (n : Nat) : Nat := (9*n + 9)/10

theorem two_thirds_rule (n v : Nat) : twoThirds n ≤ v ↔ 2*n ≤ 3*v := by
  unfold twoThirds
  omega

theorem three_quarters_rule (n v : Nat) : threeQuarters n ≤ v ↔ 3*n ≤ 4*v := by
  unfold threeQuarters
  omega

theorem nine_tenths_rule (n v : Nat) : nineTenths n ≤ v ↔ 9*n ≤ 10*v := by
  unfold nineTenths
  omega

theorem threshold_order (n : Nat) : twoThirds n ≤ threeQuarters n ∧ threeQuarters n ≤ nineTenths n := by
  unfold twoThirds threeQuarters nineTenths
  omega

theorem nine_tenths_unanimous_small (n : Nat) (h1 : 1 ≤ n) (h7 : n ≤ 7) :
    nineTenths n = n := by
  unfold nineTenths
  omega

theorem two_thirds_table :
    [twoThirds 3, twoThirds 4, twoThirds 5, twoThirds 6, twoThirds 7] = [2,3,4,4,5] := by decide

theorem three_quarters_table :
    [threeQuarters 3, threeQuarters 4, threeQuarters 5, threeQuarters 6, threeQuarters 7] = [3,3,4,5,6] := by decide

theorem two_thirds_overlap (n a b i : Nat)
    (ha : 2*n ≤ 3*a) (hb : 2*n ≤ 3*b) (h : a+b ≤ n+i) : n ≤ 3*i := by omega

theorem three_quarters_overlap (n a b i : Nat)
    (ha : 3*n ≤ 4*a) (hb : 3*n ≤ 4*b) (h : a+b ≤ n+i) : n ≤ 2*i := by omega

theorem nine_tenths_overlap (n a b i : Nat)
    (ha : 9*n ≤ 10*a) (hb : 9*n ≤ 10*b) (h : a+b ≤ n+i) : 4*n ≤ 5*i := by omega

-- Separately evaluated sets, not pooled vote totals.
theorem bilateral_threshold (nA nB vA vB : Nat) :
    (threeQuarters nA ≤ vA ∧ threeQuarters nB ≤ vB) ↔
    (3*nA ≤ 4*vA ∧ 3*nB ≤ 4*vB) := by
  rw [three_quarters_rule, three_quarters_rule]

#print axioms two_thirds_rule
#print axioms three_quarters_rule
#print axioms nine_tenths_rule
#print axioms threshold_order
#print axioms nine_tenths_unanimous_small
#print axioms two_thirds_table
#print axioms three_quarters_table
#print axioms two_thirds_overlap
#print axioms three_quarters_overlap
#print axioms nine_tenths_overlap
#print axioms bilateral_threshold
end Arithmetic
