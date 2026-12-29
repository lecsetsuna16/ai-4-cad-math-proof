import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round58

theorem exposed (cost term rest norm : ℝ) (e : cost = term + rest)
    (g : rest ≤ norm) (k : cost ≥ norm + term) : rest = norm := by linarith
theorem strictLoss (c x v w r : ℝ) (hv : v < 1) (hw : 0 < w)
    (hr : r ≤ c-w) (hx : x ≤ w*v+r) : x < c := by nlinarith
theorem gap (n d a : ℝ) (h : 0 < d) (g : n > a*d) : a < n/d :=
  (lt_div_iff₀ h).mpr g
end Round58
#print axioms Round58.exposed
#print axioms Round58.strictLoss
#print axioms Round58.gap
