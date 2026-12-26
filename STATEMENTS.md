# R1.3.6 companion — exact 26 frozen mathematical statements
**Academic-review appendix — DRAFT NOT SENT.** Static extraction from the exact verified original arithmetic archive, SHA-256 `2bbce336b183ed76cfb7a9f25f69c578e3a7ef26009e289fcc5d24d8b893ece4`. The 26 declaration headers below are source-exact, with only the proof-body delimiter and proof body omitted; original supporting mathematical definitions are included for interpretation. No new statements or proofs are added. These are abstract mathematics, not runnable code, a product ledger, authority policy, protocol specification, or operational instructions. Natural-number arithmetic is not bounded-runtime arithmetic.

The earlier independent Lean rerun accepted the 26 original theorem declarations. Separately, the custodian ran native non-hermetic Agda 2.9.0 / standard library 2.4.1 on fresh exact source and library trees: all 26 mapped counterparts accepted (exit 0); intentional false control rejected (exit 42, UnequalTerms). Interfaces were confined to scratch trees; the default tool-data directory was used. See [Agda local replay receipt](AGDA-REPLAY-RECEIPT.md). The mapping is not formal cross-language equivalence or independent human statement-equivalence review; external six-kernel comparator and JavaScript results remain reported, not independently rerun. No independent human review or direct academic submission is claimed. The separate proposed roster-set lemma is excluded because it is not in the frozen 26.

Interpretation note only (frozen source unchanged): the small-case nine-tenths statement checks 1 ≤ n ≤ 7; any elementary observation about 8 or 9 is not an expanded checked theorem. The allocation equations use 33 and 17 abstract parts per 50, not a specified thousandth-denominated real unit. The toy fixed-pool relation is not a real multi-account transaction system. Overlap statements assume scalar cardinality inequalities; they do not derive authenticated roster properties or signer behavior. Finite-width overflow, rounding/translation, and runtime behavior remain outside the checked unbounded natural-number domain.

## Thresholds.lean — 11 statements
Source member SHA-256: `84f5a68bf959d229309c67fb03c5c3a4a64d73594d915b799e5efe49d8749a13`

### Original abstract mathematical definitions

```lean
def twoThirds (n : Nat) : Nat := (2*n + 2)/3
def threeQuarters (n : Nat) : Nat := (3*n + 3)/4
def nineTenths (n : Nat) : Nat := (9*n + 9)/10
```

### Exact statement headers (proofs omitted)

```lean
theorem two_thirds_rule (n v : Nat) : twoThirds n ≤ v ↔ 2*n ≤ 3*v

theorem three_quarters_rule (n v : Nat) : threeQuarters n ≤ v ↔ 3*n ≤ 4*v

theorem nine_tenths_rule (n v : Nat) : nineTenths n ≤ v ↔ 9*n ≤ 10*v

theorem threshold_order (n : Nat) : twoThirds n ≤ threeQuarters n ∧ threeQuarters n ≤ nineTenths n

theorem nine_tenths_unanimous_small (n : Nat) (h1 : 1 ≤ n) (h7 : n ≤ 7) :
    nineTenths n = n

theorem two_thirds_table :
    [twoThirds 3, twoThirds 4, twoThirds 5, twoThirds 6, twoThirds 7] = [2,3,4,4,5]

theorem three_quarters_table :
    [threeQuarters 3, threeQuarters 4, threeQuarters 5, threeQuarters 6, threeQuarters 7] = [3,3,4,5,6]

theorem two_thirds_overlap (n a b i : Nat)
    (ha : 2*n ≤ 3*a) (hb : 2*n ≤ 3*b) (h : a+b ≤ n+i) : n ≤ 3*i

theorem three_quarters_overlap (n a b i : Nat)
    (ha : 3*n ≤ 4*a) (hb : 3*n ≤ 4*b) (h : a+b ≤ n+i) : n ≤ 2*i

theorem nine_tenths_overlap (n a b i : Nat)
    (ha : 9*n ≤ 10*a) (hb : 9*n ≤ 10*b) (h : a+b ≤ n+i) : 4*n ≤ 5*i

theorem bilateral_threshold (nA nB vA vB : Nat) :
    (threeQuarters nA ≤ vA ∧ threeQuarters nB ≤ vB) ↔
    (3*nA ≤ 4*vA ∧ 3*nB ≤ 4*vB)
```

## Allocation.lean — 9 statements
Source member SHA-256: `620455031904b2d30ad8957dd1e713000f282bdff5fd2b0c0c44860cc0488b98`

### Original abstract mathematical definitions

```lean
def treasury (k : Nat) : Nat := 33*k
def founders (k : Nat) : Nat := 17*k
```

### Exact statement headers (proofs omitted)

```lean
theorem allocation_total (k : Nat) :
    treasury k + founders k = 50*k

theorem allocation_exact_treasury (k : Nat) :
    100*treasury k = 66*(50*k)

theorem allocation_exact_founders (k : Nat) :
    100*founders k = 34*(50*k)

theorem allocation_unique (k t f : Nat)
    (ht : 100*t = 66*(50*k)) (hf : t+f = 50*k) :
    t = treasury k ∧ f = founders k

theorem transfer_conserves (a b x : Nat) (h : x ≤ a) :
    (a-x)+(b+x)=a+b

theorem fee_partition (gross fee : Nat) (h : fee ≤ gross) :
    gross-fee+fee=gross

theorem reservation_partition (old reserve x : Nat) (h : x ≤ old) :
    (old-x)+(reserve+x)=old+reserve

theorem reservation_roundtrip (old reserve x : Nat) (h : x ≤ old) :
    (old-x)+x=old ∧ (reserve+x)-x=reserve

theorem exact_pool_granularity (pool t : Nat)
    (h : 100*t = 66*pool) : pool % 50 = 0
```

## ToyAccounting.lean — 6 statements
Source member SHA-256: `c62356863bd60e1115c3b06a3569089b1f2aae7d87c7256642792c8d6a696fe5`

### Original abstract mathematical definitions

```lean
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

inductive Trace : Balances → Balances → Prop where
  | refl (s : Balances) : Trace s s
  | extend {a b c : Balances} : Trace a b → Move b c → Trace a c

def initial (k : Nat) : Balances := ⟨17*k,0,0,33*k,0,0,0⟩
```

### Exact statement headers (proofs omitted)

```lean
theorem step_conserves {a b : Balances} (h : Move a b) :
    total b = total a

theorem trace_conserves {a b : Balances} (h : Trace a b) :
    total b = total a

theorem trace_no_supply_increase {a b : Balances} (h : Trace a b) :
    total b ≤ total a

theorem trace_no_supply_decrease {a b : Balances} (h : Trace a b) :
    total a ≤ total b

theorem initial_total (k : Nat) : total (initial k) = 50*k

theorem arbitrary_trace_fixed_pool (k : Nat) {s : Balances}
    (h : Trace (initial k) s) : total s = 50*k
```

## Original statement correspondence (historical archive)

Exact archived TSV. SHA-256: `4d70c1c58221aecfb010e77f2c9bdb7548e8acd21d7fb5b1687b7cf2bfaabd3d`. Original row order retained; the archive labels the independent semantic review NOT_RUN. This is a mapping, not a formal equivalence proof.

```text
lean_declaration	agda_module	agda_declaration	agda_type_check	independent_semantic_review
two_thirds_table	ArithmeticCore.agda	two-thirds-table	PASS	NOT_RUN
three_quarters_table	ArithmeticCore.agda	three-quarters-table	PASS	NOT_RUN
nine_tenths_unanimous_small	ArithmeticCore.agda	nine-tenths-unanimous-small	PASS	NOT_RUN
allocation_total	ArithmeticCore.agda	allocation-total	PASS	NOT_RUN
transfer_conserves	ArithmeticCore.agda	transfer-conserves	PASS	NOT_RUN
fee_partition	ArithmeticCore.agda	fee-partition	PASS	NOT_RUN
reservation_partition	ArithmeticCore.agda	reservation-partition	PASS	NOT_RUN
reservation_roundtrip	ArithmeticCore.agda	reservation-roundtrip	PASS	NOT_RUN
allocation_exact_treasury	ScaleChecks.agda	allocation-exact-treasury	PASS	NOT_RUN
allocation_exact_founders	ScaleChecks.agda	allocation-exact-founders	PASS	NOT_RUN
allocation_unique	UniqueCheck.agda	allocation-unique	PASS	NOT_RUN
two_thirds_overlap	OverlapArithmetic.agda	two-thirds-overlap	PASS	NOT_RUN
three_quarters_overlap	OverlapArithmetic.agda	three-quarters-overlap	PASS	NOT_RUN
nine_tenths_overlap	OverlapArithmetic.agda	nine-tenths-overlap	PASS	NOT_RUN
two_thirds_rule	CeilingChecks.agda	two-thirds-rule	PASS	NOT_RUN
three_quarters_rule	CeilingChecks.agda	three-quarters-rule	PASS	NOT_RUN
nine_tenths_rule	CeilingChecks.agda	nine-tenths-rule	PASS	NOT_RUN
threshold_order	RatioChecks.agda	threshold-order	PASS	NOT_RUN
bilateral_threshold	RatioChecks.agda	bilateral-threshold	PASS	NOT_RUN
exact_pool_granularity	GranularityCheck.agda	exact-pool-granularity	PASS	NOT_RUN
step_conserves	ToyConservation.agda	step-conserves	PASS	NOT_RUN
trace_conserves	ToyConservation.agda	trace-conserves	PASS	NOT_RUN
trace_no_supply_increase	ToyConservation.agda	trace-no-supply-increase	PASS	NOT_RUN
trace_no_supply_decrease	ToyConservation.agda	trace-no-supply-decrease	PASS	NOT_RUN
initial_total	ToyConservation.agda	initial-total	PASS	NOT_RUN
arbitrary_trace_fixed_pool	ToyConservation.agda	arbitrary-trace-fixed-pool	PASS	NOT_RUN
```

