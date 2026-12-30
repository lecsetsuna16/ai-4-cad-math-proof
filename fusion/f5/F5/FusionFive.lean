import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace FusionFive

theorem circle (t : ℝ) : (1-t^2)^2+(2*t)^2=(1+t^2)^2 := by ring

theorem angle (t : ℝ) :
    (1-t^2)*2-(2*t)*(-2*t)=2*(1+t^2) := by ring

theorem gauge (b n : ℝ) :
    (4*n/3)*b+3*(b-b*(1+4*n/9))=0 := by ring

theorem jet_order (a b w v : ℝ) :
    (a*w)*v-(a*v)*w=0 ∧ ((a+b)*w)*v-(a*v)*w=b*w*v := by
  constructor <;> ring

theorem cusp (h y r : ℝ) (hh : 0 ≤ h) (hr : h ≤ r)
    (outside : r^2 ≤ (r-h)^2+y^2) : r*h ≤ y^2 := by
  nlinarith only [outside, mul_nonneg hh (sub_nonneg.mpr hr)]

theorem positive_direction (a b v : ℝ) (hb : 0 < b) (hv : 0 < v)
    (h : a ≤ 2*b) (lo : b ≤ a) :
    2*(a-b)*v ≤ 1+a*b*v^2 := by
  nlinarith only [sq_nonneg (1-b*v),mul_nonneg (mul_nonneg hb.le (sub_nonneg.mpr lo)) (sq_nonneg v),
    mul_nonneg hv.le (sub_nonneg.mpr h)]

theorem lift (a b c x y : ℝ) :
    a*(b*y-x)-(1-a)*(x-c*y)=y*(c+(b-c)*a)-x := by ring

theorem monotonicity (a b c m x y : ℝ)
    (ha : m+c ≤ a) (hb : m+c ≤ b) (hc : 0 ≤ c) :
    m*(x^2+y^2) ≤ a*x^2+b*y^2+2*c*x*y := by
  nlinarith only [mul_nonneg (sub_nonneg.mpr ha) (sq_nonneg x),
    mul_nonneg (sub_nonneg.mpr hb) (sq_nonneg y), mul_nonneg hc (sq_nonneg (x+y))]

end FusionFive
#print axioms FusionFive.circle
#print axioms FusionFive.angle
#print axioms FusionFive.gauge
#print axioms FusionFive.jet_order
#print axioms FusionFive.cusp
#print axioms FusionFive.positive_direction
#print axioms FusionFive.lift
#print axioms FusionFive.monotonicity
