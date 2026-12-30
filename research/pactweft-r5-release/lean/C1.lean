import Init.Data.List.Pairwise
import Init.Data.List.Perm
import Init.Omega
namespace C1

inductive Vote where
  | prepare (p v r : Nat) (just : Option (Nat × Nat))
  | commit (p v r : Nat)
  deriving DecidableEq

structure Cert where
  value : Nat
  view : Nat
  voters : List Nat
  deriving DecidableEq

structure Observation where
  votes : List Vote
  preps : List Cert
  commits : List Cert

def measure (w : Nat → Nat) (pred : Nat → Bool) : List Nat → Nat
  | [] => 0
  | p :: ps => (if pred p then w p else 0) + measure w pred ps

def weight (w : Nat → Nat) (R S : List Nat) : Nat :=
  measure w (fun p => S.contains p) R

def total (w : Nat → Nat) (R : List Nat) : Nat :=
  measure w (fun _ => true) R

def overlap (R A B : List Nat) : List Nat :=
  R.filter (fun p => A.contains p && B.contains p)

theorem overlap_member {R A B : List Nat} {p : Nat} :
    p ∈ overlap R A B ↔ p ∈ R ∧ p ∈ A ∧ p ∈ B := by
  simp [overlap]

theorem overlap_unique {R A B : List Nat} (h : R.Nodup) :
    (overlap R A B).Nodup := by
  exact List.filter_sublist.nodup h

theorem measure_congr (R : List Nat) (w : Nat → Nat) (A B : Nat → Bool)
    (h : ∀ p ∈ R, A p = B p) : measure w A R = measure w B R := by
  induction R with
  | nil => rfl
  | cons p ps ih =>
    simp only [measure]
    rw [h p (by simp), ih (fun q hq => h q (by simp [hq]))]

theorem measure_intersection_bound (R : List Nat) (w : Nat → Nat)
    (A B : Nat → Bool) :
    measure w A R + measure w B R ≤
      total w R + measure w (fun p => A p && B p) R := by
  induction R with
  | nil => simp [measure, total]
  | cons p ps ih =>
    cases ha : A p <;> cases hb : B p <;>
      simp [measure, total, ha, hb] at * <;> omega

theorem overlap_weight (R A B : List Nat) (w : Nat → Nat) :
    weight w R (overlap R A B) =
      measure w (fun p => A.contains p && B.contains p) R := by
  apply measure_congr
  intro p hp
  apply Bool.eq_iff_iff.mpr
  simp [overlap_member, hp]

theorem weighted_overlap (R A B : List Nat) (w : Nat → Nat) (Q F : Nat)
    (h : total w R + F < 2*Q)
    (ha : Q ≤ weight w R A) (hb : Q ≤ weight w R B) :
    F < weight w R (overlap R A B) := by
  have hbound := measure_intersection_bound R w
      (fun p => A.contains p) (fun p => B.contains p)
  rw [overlap_weight]
  unfold weight at ha hb
  omega

def RosterSubset (R voters : List Nat) : Prop :=
  voters.Nodup ∧ ∀ p ∈ voters, p ∈ R

theorem measure_filter_sum (R : List Nat) (w : Nat → Nat) (pred : Nat → Bool) :
    measure w pred R = ((R.filter pred).map w).sum := by
  induction R with
  | nil => rfl
  | cons p ps ih => cases hp : pred p <;> simp [measure, hp, ih]

theorem total_sum (R : List Nat) (w : Nat → Nat) :
    total w R = (R.map w).sum := by
  induction R with
  | nil => rfl
  | cons p ps ih => simp [total, measure] at *; omega

theorem weight_distinct_sum {R S : List Nat} (w : Nat → Nat)
    (hR : R.Nodup) (hS : RosterSubset R S) :
    weight w R S = (S.map w).sum := by
  unfold weight
  rw [measure_filter_sum]
  have hp : (R.filter (fun p => S.contains p)).Perm S := by
    apply (List.perm_ext_iff_of_nodup (List.filter_sublist.nodup hR) hS.1).mpr
    intro p
    simp only [List.mem_filter, List.contains_iff_mem]
    exact ⟨fun h => h.2, fun h => ⟨hS.2 p h,h⟩⟩
  exact (hp.map w).sum_nat

def PrepValid (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (O : Observation) (c : Cert) : Prop :=
  RosterSubset R c.voters ∧ Q ≤ weight w R c.voters ∧
    ∀ p ∈ c.voters, ∃ j, Vote.prepare p c.value c.view j ∈ O.votes

def CommitValid (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (O : Observation) (c : Cert) : Prop :=
  RosterSubset R c.voters ∧ Q ≤ weight w R c.voters ∧
    (∀ p ∈ c.voters, Vote.commit p c.value c.view ∈ O.votes) ∧
    ∃ b ∈ O.preps, PrepValid R w Q O b ∧ b.value = c.value ∧ b.view = c.view

def Valid (R : List Nat) (w : Nat → Nat) (Q : Nat) (O : Observation) : Prop :=
  (∀ c ∈ O.preps, PrepValid R w Q O c) ∧
  (∀ c ∈ O.commits, CommitValid R w Q O c) ∧
  (∀ p v r j val, Vote.prepare p v r (some (j,val)) ∈ O.votes →
      ∃ b ∈ O.preps, PrepValid R w Q O b ∧ b.value = val ∧ b.view = j)

def InInterval (r s v : Nat) (just : Option (Nat × Nat)) : Prop :=
  ∃ j, just = some (j,v) ∧ r < j ∧ j < s

-- Different values (and different tags where appropriate) imply distinct records.
inductive Slashable (O : Observation) (p : Nat) : Prop where
  | s1pp (v v' r : Nat) (j j' : Option (Nat × Nat)) :
    v ≠ v' → Vote.prepare p v r j ∈ O.votes →
    Vote.prepare p v' r j' ∈ O.votes → Slashable O p
  | s1cc (v v' r : Nat) :
    v ≠ v' → Vote.commit p v r ∈ O.votes →
    Vote.commit p v' r ∈ O.votes → Slashable O p
  | s1cp (v v' r : Nat) (j : Option (Nat × Nat)) :
    v ≠ v' → Vote.commit p v r ∈ O.votes →
    Vote.prepare p v' r j ∈ O.votes → Slashable O p
  | s2 (v v' r s : Nat) (j : Option (Nat × Nat)) :
    v ≠ v' → r < s → ¬ InInterval r s v' j →
    Vote.commit p v r ∈ O.votes →
    Vote.prepare p v' s j ∈ O.votes → Slashable O p

def Included (O O' : Observation) : Prop :=
  (∀ x ∈ O.votes, x ∈ O'.votes) ∧
  (∀ x ∈ O.preps, x ∈ O'.preps) ∧
  (∀ x ∈ O.commits, x ∈ O'.commits)

theorem open_world_monotonicity {O O' : Observation} {p : Nat}
    (h : Included O O') (hs : Slashable O p) : Slashable O' p := by
  cases hs with
  | s1pp v v' r j j' hn h₁ h₂ => exact .s1pp v v' r j j' hn (h.1 _ h₁) (h.1 _ h₂)
  | s1cc v v' r hn h₁ h₂ => exact .s1cc v v' r hn (h.1 _ h₁) (h.1 _ h₂)
  | s1cp v v' r j hn h₁ h₂ => exact .s1cp v v' r j hn (h.1 _ h₁) (h.1 _ h₂)
  | s2 v v' r s j hn hr hj h₁ h₂ => exact .s2 v v' r s j hn hr hj (h.1 _ h₁) (h.1 _ h₂)

def Qualifies (a b : Cert) : Prop := a.value ≠ b.value ∧ a.view < b.view

instance (a b : Cert) : Decidable (Qualifies a b) :=
  inferInstanceAs (Decidable (a.value ≠ b.value ∧ a.view < b.view))

-- Finite-list induction: no assumed minimal witness and no external event order.
theorem least_incompatible (a : Cert) (cs : List Cert)
    (h : ∃ c ∈ cs, Qualifies a c) :
    ∃ c ∈ cs, Qualifies a c ∧
      ∀ b ∈ cs, Qualifies a b → c.view ≤ b.view := by
  induction cs with
  | nil => simp at h
  | cons x xs ih =>
    by_cases ht : ∃ b ∈ xs, Qualifies a b
    · obtain ⟨c,hc,hq,hm⟩ := ih ht
      by_cases hx : Qualifies a x
      · by_cases hv : x.view ≤ c.view
        · refine ⟨x, by simp, hx, ?_⟩
          intro b hb hqb
          rcases List.mem_cons.mp hb with e | e
          · subst b; exact Nat.le_refl _
          · exact Nat.le_trans hv (hm b e hqb)
        · refine ⟨c, by simp [hc], hq, ?_⟩
          intro b hb hqb
          rcases List.mem_cons.mp hb with e | e
          · subst b; omega
          · exact hm b e hqb
      · refine ⟨c, by simp [hc], hq, ?_⟩
        intro b hb hqb
        rcases List.mem_cons.mp hb with e | e
        · subst b; exact False.elim (hx hqb)
        · exact hm b e hqb
    · obtain ⟨c,hc,hq⟩ := h
      have hx : Qualifies a x := by
        rcases List.mem_cons.mp hc with e | e
        · subst c; exact hq
        · exact False.elim (ht ⟨c,e,hq⟩)
      refine ⟨x, by simp, hx, ?_⟩
      intro b hb hqb
      rcases List.mem_cons.mp hb with e | e
      · subst b; exact Nat.le_refl _
      · exact False.elim (ht ⟨b,e,hqb⟩)

-- Actual record membership from the cert objects; no supplied cover predicate.
theorem cross_view_pair {R w Q O a c}
    (hO : Valid R w Q O) (ha : CommitValid R w Q O a)
    (hc : PrepValid R w Q O c) (hq : Qualifies a c)
    (hmin : ∀ b ∈ O.preps, Qualifies a b → c.view ≤ b.view)
    {p : Nat} (hpa : p ∈ a.voters) (hpc : p ∈ c.voters) :
    Slashable O p := by
  obtain ⟨j,hvote⟩ := hc.2.2 p hpc
  refine .s2 a.value c.value a.view c.view j hq.1 hq.2 ?_ (ha.2.2.1 p hpa) hvote
  intro hj
  obtain ⟨k,heq,hlo,hhi⟩ := hj
  rw [heq] at hvote
  obtain ⟨b,hb,_,hbv,hbr⟩ := hO.2.2 p c.value c.view k c.value hvote
  have hqb : Qualifies a b := ⟨by rw [hbv]; exact hq.1, by rw [hbr]; exact hlo⟩
  have hle := hmin b hb hqb
  omega

def CulpritSet (R : List Nat) (w : Nat → Nat) (F : Nat)
    (O : Observation) (S : List Nat) : Prop :=
  RosterSubset R S ∧ F < weight w R S ∧ ∀ p ∈ S, Slashable O p

theorem ordered_accountability {R w Q F O a b}
    (hR : R.Nodup) (hweight : total w R + F < 2*Q)
    (hO : Valid R w Q O) (ha : a ∈ O.commits) (hb : b ∈ O.commits)
    (hd : a.value ≠ b.value) (ho : a.view ≤ b.view) :
    ∃ S, CulpritSet R w F O S := by
  have va := hO.2.1 a ha
  have vb := hO.2.1 b hb
  by_cases he : a.view = b.view
  · let S := overlap R a.voters b.voters
    refine ⟨S, ⟨overlap_unique hR, ?_⟩,
      weighted_overlap R a.voters b.voters w Q F hweight va.2.1 vb.2.1, ?_⟩
    · intro p hp; exact (overlap_member.mp hp).1
    · intro p hp
      obtain ⟨_,hpa,hpb⟩ := overlap_member.mp hp
      have hv := vb.2.2.1 p hpb
      rw [← he] at hv
      exact .s1cc a.value b.value a.view hd (va.2.2.1 p hpa) hv
  · obtain ⟨back,hback,_,hv,hr⟩ := vb.2.2.2
    have hex : ∃ c ∈ O.preps, Qualifies a c :=
      ⟨back,hback, ⟨by rw [hv]; exact hd, by rw [hr]; omega⟩⟩
    obtain ⟨c,hc,hq,hm⟩ := least_incompatible a O.preps hex
    have vc := hO.1 c hc
    let S := overlap R a.voters c.voters
    refine ⟨S, ⟨overlap_unique hR, ?_⟩,
      weighted_overlap R a.voters c.voters w Q F hweight va.2.1 vc.2.1, ?_⟩
    · intro p hp; exact (overlap_member.mp hp).1
    · intro p hp
      obtain ⟨_,hpa,hpc⟩ := overlap_member.mp hp
      exact cross_view_pair hO va vc hq hm hpa hpc

theorem weighted_two_record_accountability {R w Q F O a b}
    (hR : R.Nodup) (hweight : total w R + F < 2*Q)
    (hO : Valid R w Q O) (ha : a ∈ O.commits) (hb : b ∈ O.commits)
    (hd : a.value ≠ b.value) :
    ∃ S, CulpritSet R w F O S := by
  by_cases ho : a.view ≤ b.view
  · exact ordered_accountability hR hweight hO ha hb hd ho
  · exact ordered_accountability hR hweight hO hb ha (Ne.symm hd) (by omega)

-- Independent extra numeric bound, not a statement about honest behavior.
theorem safety_under_pair_weight_bound {R w Q F O a b}
    (hR : R.Nodup) (hweight : total w R + F < 2*Q)
    (hO : Valid R w Q O) (ha : a ∈ O.commits) (hb : b ∈ O.commits)
    (bound : ∀ S, RosterSubset R S → (∀ p ∈ S, Slashable O p) →
      weight w R S ≤ F) :
    a.value = b.value := by
  by_cases hn : a.value = b.value
  · exact hn
  · obtain ⟨S,hs,hw,hp⟩ := weighted_two_record_accountability hR hweight hO ha hb hn
    have hbnd := bound S hs hp
    omega

#print axioms measure_filter_sum
#print axioms total_sum
#print axioms weight_distinct_sum
#print axioms overlap_member
#print axioms overlap_unique
#print axioms measure_congr
#print axioms measure_intersection_bound
#print axioms overlap_weight
#print axioms weighted_overlap
#print axioms open_world_monotonicity
#print axioms least_incompatible
#print axioms cross_view_pair
#print axioms ordered_accountability
#print axioms weighted_two_record_accountability
#print axioms safety_under_pair_weight_bound
end C1
