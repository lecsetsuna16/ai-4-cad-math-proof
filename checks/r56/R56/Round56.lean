import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round56

theorem four (a b c d r : ℝ)
    (i : 1-r ≤ b-a) (j : 1-r ≤ c-b) (k : 1-r ≤ d-c) (l : 1-r ≤ a-d) : 1 ≤ r := by
  linarith
theorem locked (a b c d r : ℝ)
    (i : b-a = 1) (j : c-b = 1) (k : d-c = 1) (l : 1-r ≤ a-d) : 4 ≤ r := by
  linarith
theorem telescope (a b c d : ℝ) : b-a + (c-b) + (d-c) + (a-d) = 0 := by ring
end Round56
#print axioms Round56.four
#print axioms Round56.locked
#print axioms Round56.telescope
