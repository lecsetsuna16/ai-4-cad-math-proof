import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Repair54

/-- Crossing a split station cannot keep both ordered observations strictly below
their certified one-sided costs. This also allows two different traces. -/
theorem station (s t c a b da db : ℝ) (h : s ≤ t)
    (ha : s ≤ c → a ≤ da) (hb : c ≤ t → b ≤ db) :
    min a b ≤ max da db := by
  rcases le_total s c with hs|hs
  · exact (min_le_left _ _).trans ((ha hs).trans (le_max_left _ _))
  · exact (min_le_right _ _).trans ((hb (hs.trans h)).trans (le_max_right _ _))

/-- Squared distance expansion, including a nonzero transverse residual. -/
theorem radial (d extra cross cost : ℝ) (h₁ : 0 ≤ extra) (h₂ : 0 ≤ cross)
    (h : cost = d + 2 * cross + extra) : d ≤ cost := by
  linarith

/-- Convert a staircase component into a strictly increasing parameter. -/
theorem mix (a b u v t : ℝ) (h : a ≤ b) (k : u < v)
    (hp : 0 < t) (hq : t ≤ 1) :
    (1-t)*a+t*u < (1-t)*b+t*v := by
  exact add_lt_add_of_le_of_lt (mul_le_mul_of_nonneg_left h (sub_nonneg.mpr hq))
    (mul_lt_mul_of_pos_left k hp)

theorem splitSide (a b x y : ℝ) (h : x ≤ -a) (k : b ≤ y) :
    a+b ≤ y-x := by linarith

/-- Any decoder bounded on a common history obeys the opposite-source lower bound. -/
theorem twoSources (a d err : ℝ) (h : a-d ≤ err) (k : d-(-a) ≤ err) :
    a ≤ err := by linarith

/-- A separation witness creates a necessary hitting constraint. -/
theorem cut (target norm bound peak C : ℝ)
    (hn : 0 ≤ peak) (h : target ≤ norm * peak)
    (hu : norm ≤ C) (ha : peak ≤ bound) (hc : 0 ≤ C)
    (hs : C * bound < target) : False := by
  exact (not_le_of_gt hs) (h.trans ((mul_le_mul_of_nonneg_right hu hn).trans
    (mul_le_mul_of_nonneg_left ha hc)))

/-- The binomial telescope step, given the positive row recurrence. -/
theorem telescope (a b c g k x y z : ℝ)
    (h : c*y = a*x + b*z) (hh : g = k + a*x) :
    c*y-g = b*z-k := by linarith
end Repair54
#print axioms Repair54.station
#print axioms Repair54.radial
#print axioms Repair54.mix
#print axioms Repair54.splitSide
#print axioms Repair54.twoSources
#print axioms Repair54.cut
#print axioms Repair54.telescope
