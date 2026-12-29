import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round60

theorem combine (x y r s w : ℝ) (h : x ≤ r) (k : y ≤ s) (p : 0 ≤ w) (q : w ≤ 1) :
    w*x+(1-w)*y ≤ w*r+(1-w)*s := by
  nlinarith [mul_le_mul_of_nonneg_left h p, mul_le_mul_of_nonneg_left k (sub_nonneg.mpr q)]
theorem same (t g e a : ℝ) (h : 0 ≤ e) (l : -1 ≤ a) (r : a ≤ 1) :
    -e ≤ (t-g+e*(1+a))-(t-g+e) ∧ (t-g+e*(1+a))-(t-g+e) ≤ e := by
  constructor <;> nlinarith
theorem flip (x : ℝ) (h : 4101/4096 ≤ x) :
    5-2001/20000+(1+x)/10 ≥ (5:ℝ)+2001/20000 := by linarith
theorem separate (a b e g t : ℝ) (l : a ≤ t-g+e) (r : t+g-e ≤ b) (m : e < g) :
    a < t ∧ t < b := by constructor <;> linarith
theorem angular (a b c : ℝ) (p : a ≤ 581*(22/7)^2/(8*54^2))
    (q : b ≤ 266*(22/7)^2/(8*39^2)) (r : c ≤ 2340/65536) : a+b+c < 1/2 := by linarith
theorem depth (v e : ℝ) (x : v ≤ 8/262144) (h : e ≤ 1/10) :
    v+e < 2001/20000 := by linarith
end Round60
#print axioms Round60.combine
#print axioms Round60.same
#print axioms Round60.flip
#print axioms Round60.separate
#print axioms Round60.angular
#print axioms Round60.depth
