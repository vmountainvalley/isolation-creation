namespace ConditionalNoFraming

inductive Phase where | prepare | commit
  deriving DecidableEq, Repr

structure Vote where
  phase : Phase
  value : Nat
  view : Nat
  just : Option (Nat × Nat) := none
  deriving DecidableEq, Repr

-- A literal citation satisfies the C1 interval; no cryptographic claim.
def Justifies (old new : Vote) : Prop :=
  match new.just with
  | none => False
  | some (j,v) => v = new.value ∧ old.view < j ∧ j < new.view

def SameViewBad (a b : Vote) : Prop := a.view = b.view ∧ a.value ≠ b.value

def DirectedBad (a b : Vote) : Prop :=
  a.phase = .commit ∧ b.phase = .prepare ∧ a.value ≠ b.value ∧
  a.view < b.view ∧ ¬ Justifies a b

def BadPair (a b : Vote) : Prop :=
  SameViewBad a b ∨ DirectedBad a b ∨ DirectedBad b a

@[reducible] instance instDecidableJustifies (old new : Vote) :
    Decidable (Justifies old new) := by
  unfold Justifies
  cases new.just with
  | none => infer_instance
  | some p =>
    rcases p with ⟨j,v⟩
    infer_instance

@[reducible] instance instDecidableSameViewBad (a b : Vote) :
    Decidable (SameViewBad a b) := by
  unfold SameViewBad
  infer_instance

@[reducible] instance instDecidableDirectedBad (a b : Vote) :
    Decidable (DirectedBad a b) := by
  unfold DirectedBad
  infer_instance

@[reducible] instance instDecidableBadPair (a b : Vote) :
    Decidable (BadPair a b) := by
  unfold BadPair
  infer_instance

-- Newest first. The local view never decreases; both phases agree in a view.
def NextOrder (x : Vote) : List Vote → Prop
  | [] => True
  | y :: _ => y.view ≤ x.view ∧ (y.view = x.view → y.value = x.value)

-- One plus the largest earlier conflicting commit view; 0 means none.
def conflictFloor (v : Nat) : List Vote → Nat
  | [] => 0
  | x :: xs =>
    if x.phase = .commit ∧ x.value ≠ v then
      max (x.view + 1) (conflictFloor v xs)
    else conflictFloor v xs

def PrepareGuard (x : Vote) (xs : List Vote) : Prop :=
  x.phase = .prepare →
    conflictFloor x.value xs = 0 ∨
      ∃ j, x.just = some (j,x.value) ∧
        conflictFloor x.value xs ≤ j ∧ j < x.view

inductive Legal : List Vote → Prop where
  | nil : Legal []
  | cons {x xs} : Legal xs → NextOrder x xs → PrepareGuard x xs → Legal (x :: xs)

theorem legal_parts {x xs} (h : Legal (x :: xs)) :
    Legal xs ∧ NextOrder x xs ∧ PrepareGuard x xs := by
  cases h with
  | cons ht ho hp => exact ⟨ht,ho,hp⟩

theorem earlier_order (xs : List Vote) (hl : Legal xs) (x y : Vote)
    (ho : NextOrder x xs) (hy : y ∈ xs) :
    y.view ≤ x.view ∧ (y.view = x.view → y.value = x.value) := by
  induction xs generalizing x y with
  | nil => simp at hy
  | cons z zs ih =>
    have parts := legal_parts hl
    have hz : z.view ≤ x.view ∧ (z.view = x.view → z.value = x.value) := ho
    rcases List.mem_cons.mp hy with hy | hy
    · subst y
      exact hz
    · have h := ih parts.1 z y parts.2.1 hy
      constructor
      · exact Nat.le_trans h.1 hz.1
      · intro heq
        have hzy : z.view ≤ y.view := by simpa [heq] using hz.1
        have hyz := Nat.le_antisymm h.1 hzy
        have hzx : z.view = x.view := hyz.symm.trans heq
        exact (h.2 hyz).trans (hz.2 hzx)

theorem floor_bounds (v : Nat) (xs : List Vote) (a : Vote)
    (ha : a ∈ xs) (hc : a.phase = .commit) (hd : a.value ≠ v) :
    a.view + 1 ≤ conflictFloor v xs := by
  induction xs with
  | nil => simp at ha
  | cons x xs ih =>
    rcases List.mem_cons.mp ha with ha | ha
    · subst x
      have hx : a.phase = .commit ∧ a.value ≠ v := ⟨hc, hd⟩
      simpa [conflictFloor, hx] using
        (Nat.le_max_left (a.view + 1) (conflictFloor v xs))
    · by_cases hx : x.phase = .commit ∧ x.value ≠ v
      · simpa [conflictFloor, hx] using
          (Nat.le_trans (ih ha) (Nat.le_max_right (x.view + 1) (conflictFloor v xs)))
      · simpa [conflictFloor, hx] using ih ha

theorem guard_justifies {x y : Vote} {xs : List Vote}
    (hp : PrepareGuard x xs) (hy : y ∈ xs) (hc : y.phase = .commit)
    (hprep : x.phase = .prepare) (hne : y.value ≠ x.value) : Justifies y x := by
  have hb := floor_bounds x.value xs y hy hc hne
  rcases hp hprep with hz | ⟨j,hj,hfloor,hlt⟩
  · rw [hz] at hb
    exact False.elim (Nat.not_succ_le_zero y.view hb)
  · have hltOld : y.view < j := Nat.lt_of_succ_le (Nat.le_trans hb hfloor)
    simp [Justifies, hj, hltOld, hlt]

theorem bad_symm {a b : Vote} (h : BadPair a b) : BadPair b a := by
  rcases h with ⟨hv,hn⟩ | h | h
  · exact Or.inl ⟨hv.symm,Ne.symm hn⟩
  · exact Or.inr (Or.inr h)
  · exact Or.inr (Or.inl h)

theorem no_bad_self (a : Vote) : ¬ BadPair a a := by
  simp [BadPair, SameViewBad, DirectedBad]

theorem no_bad_earlier {x y : Vote} {xs : List Vote}
    (hl : Legal (x :: xs)) (hy : y ∈ xs) : ¬ BadPair y x := by
  have parts := legal_parts hl
  have ord := earlier_order xs parts.1 x y parts.2.1 hy
  intro bad
  rcases bad with ⟨hv,hn⟩ | ⟨hc,hp,hn,_,hj⟩ | ⟨_,_,_,hlt,_⟩
  · exact hn (ord.2 hv)
  · exact hj (guard_justifies parts.2.2 hy hc hp hn)
  · exact (Nat.not_lt_of_ge ord.1) hlt

theorem legal_no_bad_pair (xs : List Vote) (hl : Legal xs) (a b : Vote)
    (ha : a ∈ xs) (hb : b ∈ xs) : ¬ BadPair a b := by
  induction xs generalizing a b with
  | nil => simp at ha
  | cons x xs ih =>
    have ht := (legal_parts hl).1
    rcases List.mem_cons.mp ha with ha | ha
    · subst a
      rcases List.mem_cons.mp hb with hb | hb
      · subst b
        exact no_bad_self x
      · intro h
        exact no_bad_earlier hl hb (bad_symm h)
    · rcases List.mem_cons.mp hb with hb | hb
      · subst b
        exact no_bad_earlier hl ha
      · exact ih ht a b ha hb

-- Conditional honest attribution: every admitted record bearing p is actually
-- in p's independently legal local signing history. No global log completeness.
def AuthenticFor (O : List (Nat × Vote)) (p : Nat) (localHist : List Vote) : Prop :=
  ∀ v, (p,v) ∈ O → v ∈ localHist

theorem honest_no_framing (O : List (Nat × Vote)) (p : Nat) (localHist : List Vote)
    (compliant : Legal localHist) (auth : AuthenticFor O p localHist) :
    ¬ ∃ a b, (p,a) ∈ O ∧ (p,b) ∈ O ∧ BadPair a b := by
  rintro ⟨a,b,ha,hb,hbad⟩
  exact legal_no_bad_pair localHist compliant a b (auth a ha) (auth b hb) hbad

-- Concrete non-vacuity and semantic controls.
def c1 : Vote := ⟨.commit,0,1,none⟩
def p3good : Vote := ⟨.prepare,1,3,some (2,1)⟩
def p3missing : Vote := ⟨.prepare,1,3,none⟩
def p1other : Vote := ⟨.prepare,1,1,none⟩
def p3old : Vote := ⟨.prepare,1,3,some (1,1)⟩
def p3new : Vote := ⟨.prepare,1,3,some (3,1)⟩

theorem compliant_example : Legal [p3good,c1] := by
  have hc : Legal [c1] := by
    apply Legal.cons Legal.nil
    · trivial
    · simp [PrepareGuard,c1]
  apply Legal.cons hc
  · simp [NextOrder,p3good,c1]
  · intro _
    right
    exact ⟨2,by decide,by decide,by decide⟩

theorem example_no_bad : ¬ BadPair c1 p3good :=
  legal_no_bad_pair _ compliant_example _ _ (by decide) (by decide)

#print axioms legal_parts
#print axioms earlier_order
#print axioms floor_bounds
#print axioms guard_justifies
#print axioms bad_symm
#print axioms no_bad_self
#print axioms no_bad_earlier
#print axioms legal_no_bad_pair
#print axioms honest_no_framing
#print axioms compliant_example
#print axioms example_no_bad

theorem missing_citation_bad : BadPair c1 p3missing := by decide
theorem same_view_mismatch_bad : BadPair c1 p1other := by decide
theorem old_citation_bad : BadPair c1 p3old := by decide
theorem future_citation_bad : BadPair c1 p3new := by decide
#print axioms missing_citation_bad
#print axioms same_view_mismatch_bad
#print axioms old_citation_bad
#print axioms future_citation_bad
end ConditionalNoFraming
