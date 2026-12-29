import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round57

theorem sideErr (x y a b t : ℝ) (h : x ≤ a) (k : y ≤ b) (g : a+b ≤ t) :
    x+y ≤ t := by linarith
theorem propagate (w x y c r : ℝ) (p : 0 ≤ w) (h : x-y ≤ r) (k : w ≤ c) (s : 0 ≤ r) :
    w*x-w*y ≤ c*r := by
  nlinarith [mul_le_mul_of_nonneg_left h p, mul_le_mul_of_nonneg_right k s]
theorem certificate (peak lo hi r a : ℝ) (m : lo-r ≤ peak) (n : peak ≤ hi+r)
    (h : hi+r ≤ a ∨ a < lo-r) : (hi+r ≤ a ∧ peak ≤ a) ∨ (a < lo-r ∧ a < peak) := by
  rcases h with t|t
  · exact Or.inl ⟨t, n.trans t⟩
  · exact Or.inr ⟨t, t.trans_le m⟩
end Round57
#print axioms Round57.sideErr
#print axioms Round57.propagate
#print axioms Round57.certificate
