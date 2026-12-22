import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/- Algebraic steps used by the address and comparison policies.
   The chart, coverage cardinalities and asymptotics are external hypotheses. -/
namespace Signs26
set_option autoImplicit false

-- For s in a known cell, lower and upper tests of the second component.
theorem review_cut {s t l h a b d lo hi m : ℝ}
    (sl : l-a ≤ s) (su : s ≤ l+h+a)
    (r : |lo-(m-l-h-d)| ≤ b) (q : |hi-(m-l+d)| ≤ b)
    (buf : a+b < d) :
    (t ≤ lo → s+t < m) ∧ (hi < t → m < s+t) ∧
    (lo ≤ t → t ≤ hi → |s+t-m| ≤ h+d+a+b) := by
  obtain ⟨r₁,r₂⟩ := abs_le.mp r
  obtain ⟨q₁,q₂⟩ := abs_le.mp q
  refine ⟨fun _ => ?_, fun _ => ?_, fun _ _ => ?_⟩
  · linarith
  · linarith
  · rw [abs_le]
    constructor <;> linarith

-- Two possible outcomes are mandatory and the central band is excluded.
theorem promised_cut {s t l h e u v w a q : ℝ}
    (sl : l-e ≤ s) (su : s ≤ l+h+e)
    (test : |q-(u-l-h/2)| ≤ e)
    (space : h/2 + 2*e < a)
    (prior : s+t ≤ u-a ∨ u+a ≤ s+t)
    (left : u-a ≤ v) (right : w < u+a) :
    (t ≤ q → s+t ≤ v) ∧ (q < t → w < s+t) := by
  obtain ⟨t₁,t₂⟩ := abs_le.mp test
  constructor <;> intro <;> rcases prior with e | e <;> linarith

-- If the same two-dimensional report cells contain the diagonal, then they
-- contain both crossed inputs. No presumption that the two readers are independent.
theorem cross {X Y A B : Type} {x x' : X} {y y' : Y}
    (R : X → A) (S : Y → B)
    (same : (R x, S y) = (R x', S y')) :
    (R x', S y) = (R x, S y) ∧ (R x, S y') = (R x, S y) := by
  obtain ⟨u,v⟩ := Prod.mk.inj same
  rw [u,v]
  exact ⟨rfl,rfl⟩

-- On the ordered subfamily only one code component can split per point.
theorem binary_side {s t c a : ℝ} (small : s < a) (large : a < t) :
    (c ≤ a → c < t) ∧ (a < c → s < c) := by
  constructor <;> intro <;> linarith

-- Outside the path-specific finite set of thresholds there is no direct
-- correct binary label for a whole cell that crosses the acceptance line.
theorem boundary_cell {X : Type} (E : X → ℝ) {a b : X} {L : ℝ}
    (l : E a ≤ L) (r : L < E b) :
    ¬ ∃ p : Prop, (p ↔ E a ≤ L) ∧ (p ↔ E b ≤ L) := by
  rintro ⟨p,i,j⟩
  exact (not_le.mpr r) (j.mp (i.mpr l))

-- A purely geometric sign change can stay below one lattice step.
theorem lattice_side {x a b c h : ℝ}
    (lo : 0 < a) (hi : a < h) (lo' : 0 < b) (hi' : b < h)
    (spacing : c ≤ x ∨ x+h ≤ c) :
    (x+a < c ∧ x+b < c) ∨ (c < x+a ∧ c < x+b) := by
  rcases spacing with k | k
  · right; constructor <;> linarith
  · left; constructor <;> linarith

-- Degree budget: split off a lower interval and retain a smaller high-high problem.
theorem next_capacity (n l b : ℕ) (ok : n-l < 2*b) :
    n - min n (l+b) < b ∨ n ≤ l+b := by omega

-- Test line passes through the middle of two consecutive sum levels.
theorem phase (n h u : ℝ) (align : u = (n-1/2)*h) :
    n*h = u+h/2 ∧ (n-1)*h = u-h/2 := by
  rw [align]
  constructor <;> ring

#print axioms Signs26.review_cut
#print axioms Signs26.promised_cut
#print axioms Signs26.cross
#print axioms Signs26.binary_side
#print axioms Signs26.boundary_cell
#print axioms Signs26.lattice_side
#print axioms Signs26.next_capacity
#print axioms Signs26.phase
end Signs26
