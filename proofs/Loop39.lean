import Mathlib.Topology.Compactness.Compact
import Mathlib.LinearAlgebra.LinearIndependent.Basic
import Mathlib.Data.Finset.Max

namespace Loop39
set_option autoImplicit false
variable {X Q K : Type} {n : ℕ}

/-- Each strict violation is open in the source. No compactness of the address set. -/
theorem finiteSites [TopologicalSpace X] (S : Set X) (hs : IsCompact S)
    (bad : Q → Set X) (ho : ∀ q, IsOpen (bad q))
    (he : ∀ x ∈ S, ∃ q, x ∈ bad q) :
    ∃ R : Finset Q, ∀ x ∈ S, ∃ q ∈ R, x ∈ bad q := by
  have h : S ⊆ ⋃ q, bad q := fun x hx => Set.mem_iUnion.mpr (he x hx)
  obtain ⟨R,g⟩ := hs.elim_finite_subcover bad ho h
  refine ⟨R, fun x hx => ?_⟩
  obtain ⟨q,hq⟩ := Set.mem_iUnion.mp (g hx)
  obtain ⟨t,w⟩ := Set.mem_iUnion.mp hq
  exact ⟨q,t,w⟩

variable [Field K]

theorem triangle (D : Fin n → X → K) (p : Fin n → X)
    (diag : ∀ i, D i (p i) ≠ 0)
    (above : ∀ i j, i < j → D j (p i) = 0) : LinearIndependent K D := by
  classical
  rw [Fintype.linearIndependent_iff]
  intro w hw i
  by_contra hn
  let s := Finset.univ.filter (fun j => w j ≠ 0)
  have ne : s.Nonempty := ⟨i, by simp [s,hn]⟩
  let k := s.min' ne
  have hk : w k ≠ 0 := (Finset.mem_filter.mp (s.min'_mem ne)).2
  have z := congrFun hw (p k)
  simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at z
  rw [Finset.sum_eq_single k] at z
  · exact mul_ne_zero hk (diag k) z
  · intro j _ hj
    by_cases e : w j = 0
    · rw [e,zero_mul]
    have hj' : k ≤ j := s.min'_le j (by simp [s,e])
    rw [above k j (lt_of_le_of_ne hj' (Ne.symm hj)),mul_zero]
  · simp

/-- Column zero is constant. Other columns are differences of successive predictions.
    The sample p 0 is an old source, each p i with i>0 broke the preceding tree. -/
def diff (f : Fin n → X → K) (i : Fin n) : X → K :=
  if hi : 0 < i.val then f i - f ⟨i.val-1, by omega⟩ else fun _ => 1

theorem correctionColumns (f : Fin n → X → K) (y : X → K) (p : Fin n → X)
    (fits : ∀ i j, j ≤ i → f i (p j) = y (p j))
    (fails : ∀ i j : Fin n, i.val+1 = j.val → f i (p j) ≠ y (p j)) :
    LinearIndependent K (diff f) := by
  apply triangle _ p
  · intro i
    by_cases a : 0 < i.val
    · let j : Fin n := ⟨i.val-1, by omega⟩
      have e : (diff f) i = f i - f j := dif_pos a
      rw [e, Pi.sub_apply, fits i i le_rfl]
      exact sub_ne_zero.mpr (Ne.symm (fails j i (by simp [j]; omega)))
    · simp [diff,a]
  · intro i j lt
    have a : 0 < j.val := by omega
    let k : Fin n := ⟨j.val-1, by omega⟩
    have e : diff f j = f j - f k := dif_pos a
    have l : i ≤ k := by change i.val ≤ j.val-1; omega
    rw [e, Pi.sub_apply, fits j i lt.le, fits k i l, sub_self]

/-- A set of worlds sufficient to test vanishing in a class of functions
    preserves all leaf / label events whose indicators belong to that class. -/
theorem eventWitness (S : Set X) (V : Set (X → K))
    (sep : ∀ f ∈ V, (∀ x ∈ S, f x = 0) → ∀ x, f x = 0)
    (event : X → Prop) (g : X → K) (hg : g ∈ V)
    (iffg : ∀ x, event x ↔ g x ≠ 0) (ex : ∃ x, event x) :
    ∃ x ∈ S, event x := by
  classical
  by_contra! h
  obtain ⟨u,v⟩ := ex
  apply (iffg u).mp v
  apply sep g hg _ u
  intro x xS
  by_contra hx
  exact h x xS ((iffg x).mpr hx)

/-- Outer verification plus optimality on actual witnesses. Price may depend on the path. -/
theorem sandwich {P : Type} (S : Set X) (ok : P → X → Prop)
    (price : P → X → ℕ) (a : P) (b : ℕ)
    (inner : ∀ d : P, (∀ x ∈ S, ok d x) → ∃ x ∈ S, b ≤ price d x)
    (outer : ∀ x, ok a x ∧ price a x ≤ b) :
    (∀ x, ok a x ∧ price a x ≤ b) ∧ (∀ d : P, (∀ x, ok d x) → ∃ x, b ≤ price d x) := by
  refine ⟨outer,fun d h => ?_⟩
  obtain ⟨x,_,g⟩ := inner d (fun x _ => h x)
  exact ⟨x,g⟩

end Loop39
#print axioms Loop39.finiteSites
#print axioms Loop39.triangle
#print axioms Loop39.correctionColumns
#print axioms Loop39.eventWitness
#print axioms Loop39.sandwich
