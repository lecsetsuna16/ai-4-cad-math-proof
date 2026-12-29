import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Round63

def moment (V x d R : ℝ) :=
  3*V^2 + V*(1-6*x*(1-x)+2*d*(1-2*x)+d^2) - R^2*(V+d^2)

theorem exactGap (V x d R : ℝ) :
    (3*V+3/2-R^2)*(V+d^2) - moment V x d R =
    2*V*(d-(1-2*x)/2)^2 + 8*V*x*(1-x) + (3/2)*d^2 := by
  unfold moment
  ring

theorem span (V x d R : ℝ) (hv : 0 < V) (h0 : 0 < x) (h1 : x < 1)
    (h : 0 ≤ moment V x d R) : R^2 < 3*V + 3/2 := by
  have a := mul_nonneg (show 0 ≤ 2*V by linarith) (sq_nonneg (d-(1-2*x)/2))
  have b := mul_pos (mul_pos (show 0 < 8*V by linarith) h0) (sub_pos.mpr h1)
  have c : 0 < (3*V+3/2-R^2)*(V+d^2) := by
    linarith [exactGap V x d R, sq_nonneg d]
  by_contra hn
  have u : 3*V+3/2-R^2 ≤ 0 := by linarith
  have w : 0 ≤ V+d^2 := by linarith [sq_nonneg d]
  exact (not_le_of_gt c) (mul_nonpos_of_nonpos_of_nonneg u w)

def gram (a b l r : ℝ) := (1+a*b)^2+(a+b-l)^2+2*(1-r)

theorem refSOS (a b : ℝ) :
    3*gram a b 0 0 - (1+a^2)*(1+b^2) =
    2*(a+b)^2 + 2*(a*b+2)^2 := by
  unfold gram
  ring

theorem coarseFloor (a b l r : ℝ) (hl : l^2 ≤ 1/4) (hr : r ≤ 1/16) :
    (1+a^2)*(1+b^2) ≤ 6*gram a b l r := by
  have h : 0 ≤ 3*gram a b 0 0 - (1+a^2)*(1+b^2) := by
    linarith [refSOS a b, sq_nonneg (a+b), sq_nonneg (a*b+2)]
  unfold gram at *
  linarith [sq_nonneg (1+a*b), sq_nonneg (a+b-2*l)]

theorem twoGaps (a b l r u v : ℝ) (hl : l^2 ≤ 1/4) (hr : r ≤ 1/16)
    (hu : 12*u^2 ≤ 1+a^2) (hv : 12*v^2 ≤ 1+b^2) :
    0 ≤ gram a b l r - u^2*(1+b^2) - v^2*(1+a^2) + u^2*v^2 := by
  have s := mul_le_mul_of_nonneg_right hu (show 0 ≤ 1+b^2 by linarith [sq_nonneg b])
  have t := mul_le_mul_of_nonneg_right hv (show 0 ≤ 1+a^2 by linarith [sq_nonneg a])
  linarith [coarseFloor a b l r hl hr, sq_nonneg (u*v)]

theorem stencilExtreme (r : ℝ) :
   r^4 + 2*r^2 + 1/3 + 2*(r^3+r) - (r^2+1/3) - 2*r =
     r^2*(1+r)^2 := by ring

end Round63
#print axioms Round63.exactGap
#print axioms Round63.span
#print axioms Round63.refSOS
#print axioms Round63.coarseFloor
#print axioms Round63.twoGaps
#print axioms Round63.stencilExtreme
