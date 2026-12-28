import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Trim50
set_option autoImplicit false
variable {I : Type} [Fintype I]
noncomputable def distSq (x y : I → ℝ) : ℝ := ∑ i, (x i - y i)^2

/-- Euclidean weighted distance identity, coordinate by coordinate. -/
theorem weightedChord (x a b : I → ℝ) (t : ℝ) :
    distSq x (fun i => (1-t)*a i+t*b i) =
      (1-t)*distSq x a+t*distSq x b-t*(1-t)*distSq a b := by
  unfold distSq
  rw [Finset.mul_sum,Finset.mul_sum,Finset.mul_sum,← Finset.sum_add_distrib,← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro i _
  ring

/-- The interpolation parameter is the fraction of length already travelled. -/
theorem arcFraction (x a b : I → ℝ) (t L : ℝ)
    (ht : 0 ≤ t) (hu : t ≤ 1)
    (ha : distSq x a ≤ (t*L)^2) (hb : distSq x b ≤ ((1-t)*L)^2)
    (hc : distSq a b ≤ L^2) :
    distSq x (fun i => (1-t)*a i+t*b i) ≤ (L^2-distSq a b)/4 := by
  rw [weightedChord]
  calc
    _ ≤ (1-t)*(t*L)^2+t*((1-t)*L)^2-t*(1-t)*distSq a b := by
      linarith [mul_le_mul_of_nonneg_left ha (sub_nonneg.mpr hu), mul_le_mul_of_nonneg_left hb ht]
    _ = t*(1-t)*(L^2-distSq a b) := by ring
    _ ≤ (L^2-distSq a b)/4 := by
      have h : t*(1-t) ≤ 1/4 := by nlinarith [sq_nonneg (t-1/2)]
      nlinarith [mul_le_mul_of_nonneg_right h (sub_nonneg.mpr hc)]

theorem nonuniform (h : I → ℝ) (d : ℝ) (l : ∀ i, 0 ≤ h i)
    (u : ∀ i, h i ≤ d) :
    (∑ i, (h i)^5) ≤ (∑ i, h i)*d^4 := by
  rw [Finset.sum_mul]
  apply Finset.sum_le_sum
  intro i _
  have hh := pow_le_pow_left₀ (l i) (u i) 4
  calc
    _ = h i*(h i)^4 := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_left hh (l i)

/-- Bound the positive part of a bounded likelihood ratio by its secant. -/
theorem ratioSecant (a b m r : ℝ) (l : a ≤ r) (u : r ≤ b)
    (am : a ≤ m) (mb : m ≤ b) :
    (b-a)*max 0 (r-m) ≤ (b-m)*(r-a) := by
  rcases le_total r m with h|h
  · rw [max_eq_left (sub_nonpos.mpr h),mul_zero]
    exact mul_nonneg (sub_nonneg.mpr mb) (sub_nonneg.mpr l)
  · rw [max_eq_right (sub_nonneg.mpr h)]
    nlinarith [mul_nonneg (sub_nonneg.mpr u) (sub_nonneg.mpr am)]

theorem ratioGap (a b m : ℝ) :
    (b*b-m)*(m-a*a) ≤ m*(b-a)^2 := by
  nlinarith [sq_nonneg (m-a*b)]

theorem totalBudget (x y u v r k s : ℝ) 
    (hx : x ≤ r+k*u) (hy : y ≤ x+s*v) : y ≤ r+k*u+s*v := by
  linarith

theorem blend (u a e : ℝ) (p : 0 ≤ u) (q : u ≤ 1) (ha : |a| ≤ e) :
    |u*a| ≤ e := by
  rw [abs_mul, abs_of_nonneg p]
  exact le_trans (mul_le_of_le_one_left (abs_nonneg a) q) ha

/-- Each true leaf must meet the requested error on its own assigned interval. -/
inductive Partition (ok : List Bool → Prop) : List Bool → Nat → Prop
  | leaf {s} (h : ok s) : Partition ok s 1
  | split {s i j} (l : Partition ok (false::s) i) (r : Partition ok (true::s) j) :
       Partition ok s (i+j)

/-- A lower certificate may stop at an unresolved leaf. Only internal
    nodes must be ruled out as single segments. -/
inductive Forces (ok : List Bool → Prop) : List Bool → Nat → Prop
  | base {s} : Forces ok s 1
  | need {s i j} (h : ¬ ok s) (l : Forces ok (false::s) i) (r : Forces ok (true::s) j) :
       Forces ok s (i+j)

theorem nonempty {ok : List Bool → Prop} {s : List Bool} {n : Nat}
    (t : Partition ok s n) : 1 ≤ n := by
  induction t with
  | leaf => exact Nat.le_refl _
  | split _ _ l _ => exact l.trans (Nat.le_add_right ..)

theorem necessary {ok : List Bool → Prop} {s : List Bool} {n m : Nat}
    (t : Forces ok s n) (p : Partition ok s m) : n ≤ m := by
  induction t generalizing m with
  | base => exact nonempty p
  | need h _ _ l r =>
    cases p with
    | leaf g => exact False.elim (h g)
    | split a b => exact Nat.add_le_add (l a) (r b)

theorem exactCount {ok : List Bool → Prop} {s : List Bool} {n : Nat}
    (lo : Forces ok s n) (hi : Partition ok s n) :
    Partition ok s n ∧ ∀ m, Partition ok s m → n ≤ m :=
  ⟨hi, fun _ t => necessary lo t⟩
end Trim50
#print axioms Trim50.weightedChord
#print axioms Trim50.arcFraction
#print axioms Trim50.nonuniform
#print axioms Trim50.ratioSecant
#print axioms Trim50.ratioGap
#print axioms Trim50.totalBudget
#print axioms Trim50.blend
#print axioms Trim50.nonempty
#print axioms Trim50.necessary
#print axioms Trim50.exactCount
