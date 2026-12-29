import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round59

theorem opposite (x y e R : ℝ) (h : R ≤ x) (u : x-y ≤ e) (v : y-(-x) ≤ e) :
    R ≤ e := by linarith
theorem grid (r g : ℝ) (p : 6 ≤ g + r) (s : r ≤ 375/1024) :
    11/2 < g := by linarith
theorem noise (x y z e : ℝ) (p : -e ≤ x-z) (q : x-z ≤ e) (a : -e ≤ y-z) (b : y-z ≤ e) :
    -2*e ≤ x-y ∧ x-y ≤ 2*e := by constructor <;> linarith
theorem site (x : ℝ) (a : 11/2 ≤ x) (b : x ≤ 6) :
    0 ≤ 6-x ∧ 6-x ≤ 1/2 ∧ 11 < 6-(-x) := by
  constructor
  · linarith
  · constructor <;> linarith
end Round59
#print axioms Round59.opposite
#print axioms Round59.grid
#print axioms Round59.noise
#print axioms Round59.site
