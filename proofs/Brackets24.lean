import Mathlib.Data.Real.Basic
import Mathlib.Data.Finset.Card
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Brackets24
open Finset
set_option autoImplicit false

-- No monotonicity or common crossing coordinate. Ties may go either way.
theorem same_side {x y u v t h : ℝ}
    (xl : x ≤ t) (yl : y ≤ t) (tr : t ≤ u) (sr : t ≤ v)
    (xu : u-x ≤ h) (yv : v-y ≤ h) :
    |x-y| ≤ h ∧ |x-(t-h/2)| ≤ h/2 := by
  constructor <;> rw [abs_le] <;> constructor <;> linarith

-- An integer response and its closed rounding cell are sufficient. This loses
-- endpoint information only in the conservative direction.
theorem interval_split {x : ℝ} {k r : ℤ}
    (h : |x-(r : ℝ)| ≤ 1/2) :
    (r ≤ k → x ≤ (k:ℝ)+1/2) ∧ (k < r → (k:ℝ)+1/2 ≤ x) := by
  obtain ⟨p,q⟩ := abs_le.mp h
  constructor
  · intro t
    have v : (r:ℝ) ≤ k := by exact_mod_cast t
    linarith
  · intro t
    have u : k + 1 ≤ r := by omega
    have v : (k:ℝ) + 1 ≤ r := by exact_mod_cast u
    linarith

-- One same-bin pair obeys an affine slab, seen from the pivot coordinate.
theorem local_cut {a x c t e d l r : ℝ} (ha : 0 < a) (he : |e| ≤ d)
    (hl : a*l ≤ t-c-d) (hr : t-c+d ≤ a*r) :
    (c+a*x+e ≤ t → x ≤ r) ∧ (t ≤ c+a*x+e → l ≤ x) := by
  obtain ⟨p,q⟩ := abs_le.mp he
  constructor
  · intro z
    apply le_of_mul_le_mul_left _ ha
    linarith
  · intro z
    apply le_of_mul_le_mul_left _ ha
    linarith

theorem gap_from_nominal {a b c d e L w : ℝ}
    (ha : |a-c| ≤ e) (hb : |b-d| ≤ e) (hs : |c-d| ≤ L*w) :
    |a-b| ≤ 2*e+L*w := by
  obtain ⟨p,q⟩ := abs_le.mp ha
  obtain ⟨u,v⟩ := abs_le.mp hb
  obtain ⟨s,t⟩ := abs_le.mp hs
  rw [abs_le]
  constructor <;> linarith

-- A finite family of *closed* forbidden intervals of total length less
-- than the translation window cannot preclude every legal translation.
theorem spare_phase {I : Type} (s : Finset I) (l r : I → ℝ) (a b : ℝ)
    (ord : ∀ i ∈ s, l i ≤ r i)
    (budget : ∑ i ∈ s, (r i - l i) < b - a) :
    ∃ x, a ≤ x ∧ x ≤ b ∧ ∀ i ∈ s, x < l i ∨ r i < x := by
  classical
  induction s using Finset.strongInductionOn generalizing a with
  | _ s ih =>
    by_cases h : ∃ i ∈ s, l i ≤ a ∧ a ≤ r i
    · obtain ⟨i,hi,p,q⟩ := h
      let f := fun j => r j - l j
      let d := b - a - ∑ j ∈ s, f j
      have hd : 0 < d := by
        unfold d f
        linarith
      have decomp : ∑ j ∈ s.erase i, f j + f i = ∑ j ∈ s, f j :=
        Finset.sum_erase_add _ _ hi
      have step : ∑ j ∈ s.erase i, (r j - l j) < b - (r i + d/2) := by
        unfold d
        unfold f at *
        linarith
      obtain ⟨x,hx,hb,hout⟩ := ih (s.erase i) (Finset.erase_ssubset hi)
        (r i + d/2) (fun j hj => ord j (Finset.mem_of_mem_erase hj)) step
      refine ⟨x,by linarith,hb,fun j hj => ?_⟩
      by_cases eq : j = i
      · subst j
        right
        linarith
      exact hout j (Finset.mem_erase.mpr ⟨eq,hj⟩)
    · have nn : 0 ≤ ∑ i ∈ s, (r i - l i) :=
        Finset.sum_nonneg (fun j hj => sub_nonneg.mpr (ord j hj))
      refine ⟨a, le_rfl, by linarith, fun i hi => ?_⟩
      by_cases e : l i ≤ a
      · exact Or.inr (lt_of_not_ge (fun u => h ⟨i,hi,e,u⟩))
      exact Or.inl (lt_of_not_ge e)

theorem lift_bad {x y rest t g h : ℝ}
    (ypos : t ≤ y) (hh : 0 ≤ h) (b : x < rest+y^2+2*t*h)
    (more : h ≤ g) (ht : 0 ≤ t) :
    x < rest+(y+g)^2 := by
  have c := mul_le_mul ypos more hh (by linarith)
  nlinarith [sq_nonneg g]

-- x and y parameters independently determine the X and Y response codes.
-- A cylinder leaf reached on two passing sources also contains the mixed world.
theorem rectangle {I J Q A B : Type} (X : I → Q → A) (Y : J → Q → B)
    (s : Finset Q) (u v : I) (b d : J)
    (hit : ∀ i ∈ s, (X u i, Y b i) = (X v i, Y d i)) :
    ∀ i ∈ s, (X u i, Y b i) = (X v i, Y b i) := by
  intro i hi
  have hx : X u i = X v i := congrArg Prod.fst (hit i hi)
  rw [hx]

-- For positive motion in X, a verified lower bound on the projection at
-- a maximizing point gives a quantitative jump over both promise endpoints.
theorem tradeoff (m g a x c k t : ℝ) (hm : 0 < m) (ht : 0 ≤ t)
    (proj : m*a ≤ x*k) (fromGood : c+x^2 = (m-g)^2)
    (step : 2*g ≤ a*t) : (m+g)^2 ≤ c+(x+k*t)^2 := by
  have h := mul_le_mul_of_nonneg_right proj ht
  have h' := mul_le_mul_of_nonneg_left step hm.le
  nlinarith [sq_nonneg (k*t)]

end Brackets24
#print axioms Brackets24.same_side
#print axioms Brackets24.interval_split
#print axioms Brackets24.local_cut
#print axioms Brackets24.gap_from_nominal
#print axioms Brackets24.spare_phase
#print axioms Brackets24.lift_bad
#print axioms Brackets24.rectangle
#print axioms Brackets24.tradeoff
