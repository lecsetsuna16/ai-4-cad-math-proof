import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round55

theorem reach (a b u v z δ : ℝ) (ha : a-z ≤ u+δ) (hb : z-b ≤ v+δ) :
    a-b ≤ u+v+2*δ := by linarith
theorem cost (z u v w : ℝ) (h : z ≤ u) (g : 12-z ≤ v) (k : 4-z ≤ w)
    (j : 0 ≤ w) (p : 4 ≤ z ∨ z ≤ 4) : 16 ≤ 2*u+v+2*w := by
  rcases p with t|t <;> linarith
theorem margin (g a b e x y u v : ℝ) (h : g ≤ x-y)
    (r : u ≥ x-(1+a)*e) (s : v ≤ y+(1+b)*e)
    (t : (2+a+b)*e < g) : v < u := by nlinarith
end Round55
#print axioms Round55.reach
#print axioms Round55.cost
#print axioms Round55.margin
