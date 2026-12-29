import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round61

/-- Bounded absolute gain pays twice every unit of negative mass. -/
theorem mass (pos neg a : ℝ) (h : pos-neg=1) (g : pos+neg ≤ a) :
    2*neg ≤ a-1 := by linarith

theorem gap_identity (m k l x : ℝ) :
    4*(m-1)*((m-1)*x^2-m*(k+l-1)*x+m*k*l) =
    (2*(m-1)*x-m*(k+l-1))^2 + m*(4*(m-1)*k*l-m*(k+l-1)^2) := by ring

theorem gap_nonnegative (m k l x : ℝ) (hm : 1 < m)
    (hc : m*(k+l-1)^2 ≤ 4*(m-1)*k*l) :
    0 ≤ (m-1)*x^2-m*(k+l-1)*x+m*k*l := by
  have h : 0 < 4*(m-1) := by linarith
  have r := mul_nonneg (show 0 ≤ m by linarith) (sub_nonneg.mpr hc)
  apply nonneg_of_mul_nonneg_right _ h
  rw [gap_identity]
  exact add_nonneg (sq_nonneg _) r

theorem gap_violation (m k l x : ℝ) (hm : 1 < m)
    (hc : 4*(m-1)*k*l < m*(k+l-1)^2)
    (hx : 2*(m-1)*x = m*(k+l-1)) :
    (m-1)*x^2-m*(k+l-1)*x+m*k*l < 0 := by
  by_contra hn
  have h := mul_nonneg (show 0 ≤ 4*(m-1) by linarith) (le_of_not_gt hn)
  rw [gap_identity, hx, sub_self, zero_pow (by decide : (2:ℕ) ≠ 0), zero_add] at h
  exact (not_lt_of_ge h) (mul_neg_of_pos_of_neg (by linarith) (sub_neg.mpr hc))

theorem two_strips (base high rem δ : ℝ) (b : base < 0)
    (h : high*δ ≤ -base/2) (k : rem = base + high*δ) : rem < 0 := by linarith
theorem midpoint (a b c d : ℝ) (m : a+b=c+d) (x : 0 ≤ c) (y : 0 ≤ d) :
    0 ≤ (a+b)/2 := by linarith
theorem centered (r t : ℝ) :
    (r-t)^2 = (1-2*t)*(r-t)+t*(1-t)+(r^2-r) := by ring
end Round61
#print axioms Round61.mass
#print axioms Round61.gap_identity
#print axioms Round61.gap_nonnegative
#print axioms Round61.gap_violation
#print axioms Round61.two_strips
#print axioms Round61.midpoint
#print axioms Round61.centered
