import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round62

/-- The integer quadratic gap polynomial. -/
def D (n a b : ℝ) := 4*(n-1)*a*b - n*(a+b-1)^2

theorem forward (n a b : ℝ) (h : 0 ≤ D n a b) (k : a+b+1 ≤ n) :
    0 ≤ D n (a+1) (b+1) := by
  unfold D at *
  linarith

theorem backward (n a b : ℝ) (h : 0 ≤ D n a b) (k : n+1 ≤ a+b) :
    0 ≤ D n (a-1) (b-1) := by
  unfold D at *
  linarith

theorem cross (n a b : ℝ) (h : 0 ≤ D n a b) (g : a+2 ≤ b)
    (lo : 0 ≤ a) (hi : b ≤ n) :
    0 ≤ D n (a+1) b ∧ 0 ≤ D n a (b-1) := by
  have hp : 0 ≤ n := by linarith
  have hg := mul_le_mul_of_nonneg_left g hp
  unfold D at *
  constructor <;> linarith

/-- Check the two shifted gaps after pressing a chain towards the center. -/
theorem splice (n a b : ℝ) (lo : 0 ≤ a) (hi : b ≤ n) (step : a+1 ≤ b)
    (h : 0 ≤ D n a b) (intgap : a+1 = b ∨ a+2 ≤ b) :
    let x := if 2*a ≤ n then a+1 else a
    let y := if 2*b ≤ n then b+1 else b
    x = y ∨ (x < y ∧ 0 ≤ D n x y ∧ 0 ≤ D n (x-1) (y-1)) := by
  dsimp only
  by_cases s : 2*a ≤ n
  · rw [if_pos s]
    by_cases t : 2*b ≤ n
    · rw [if_pos t, add_sub_cancel_right, add_sub_cancel_right]
      exact Or.inr ⟨by linarith, forward n a b h (by linarith), h⟩
    · rw [if_neg t]
      rcases intgap with h0|h0
      · exact Or.inl h0
      · rw [add_sub_cancel_right]
        exact Or.inr ⟨by linarith, cross n a b h h0 lo hi⟩
  · have t : ¬ 2*b ≤ n := by linarith
    rw [if_neg s, if_neg t]
    exact Or.inr ⟨by linarith, h, backward n a b h (by linarith)⟩

theorem controls (m r a b u v : ℝ) (p : u+v = m) (q : a*u+b*v = m*r) :
    (b-a)*u = m*(b-r) ∧ (b-a)*v = m*(r-a) := by
  constructor <;> nlinarith [congrArg (fun z => b*z) p, congrArg (fun z => a*z) p]

theorem tail (g e C : ℝ) (a : g < 0) (b : C*e ≤ -g/2) :
    g+C*e < 0 := by linarith
end Round62
#print axioms Round62.forward
#print axioms Round62.backward
#print axioms Round62.cross
#print axioms Round62.splice
#print axioms Round62.controls
#print axioms Round62.tail
