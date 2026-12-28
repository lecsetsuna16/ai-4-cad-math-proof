import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

namespace Coupled45
set_option autoImplicit false

/-- A threshold failure faces the positive cap. No direction of a particular
    counterexample has to be known when certifying every source. -/
theorem heightCap (x y z g d t : ℝ) (hd : 0 < d) (hz : 0 ≤ z)
    (hx : x^2 ≤ (g*d)^2) (hy : y^2 ≤ (g*d)^2)
    (ht : 25+2*g^2 ≤ (5+t)^2)
    (bad : ((5+t)*d)^2 < x^2+y^2+z^2) :
    5*d < z := by
  have h := mul_le_mul_of_nonneg_right ht (sq_nonneg d)
  by_contra! k
  have v := mul_nonneg (sub_nonneg.mpr k) (show 0 ≤ 5*d+z by linarith)
  nlinarith only [hx,hy,h,v,bad]

theorem slope (x z d g r : ℝ) (hz : 5*d < z) (hd : 0 < d)
    (hx : x^2 ≤ (g*d)^2) (hr : x = r*z) :
    r^2 ≤ (g/5)^2 := by
  have h : (5*d)^2 ≤ z^2 := by
    nlinarith [mul_nonneg (sub_nonneg.mpr hz.le) (show 0 ≤ z+5*d by linarith)]
  have v := mul_le_mul_of_nonneg_left h (sq_nonneg r)
  rw [hr] at hx
  apply le_of_mul_le_mul_right _ (show 0 < d^2 by positivity)
  nlinarith only [v,hx]

theorem tilt (r s k g : ℝ) (h : k^2 = 1 + r^2 + s^2) (hk : 0 ≤ k)
    (hr : r^2 ≤ (g/5)^2) (hs : s^2 ≤ (g/5)^2) :
    0 ≤ 5*(k-1) ∧ 5*(k-1) ≤ g^2/5 := by
  constructor
  · by_contra! a
    nlinarith [sq_nonneg r,sq_nonneg s]
  · nlinarith only [h,hr,hs,sq_nonneg (k-1)]

theorem supported (r s k x y z R : ℝ) (hk : k^2=1+r^2+s^2) (p : 0 ≤ k)
    (b : 0 ≤ R) (cap : x^2+y^2+z^2 ≤ R^2) :
    z+r*x+s*y ≤ R*k := by
  have iden : k^2*(x^2+y^2+z^2) - (z+r*x+s*y)^2 =
      (x-r*z)^2+(y-s*z)^2+(r*y-s*x)^2 := by rw [hk];ring
  have m := mul_le_mul_of_nonneg_left cap (sq_nonneg k)
  by_contra! hi
  have a := mul_pos (sub_pos.mpr hi) (show 0 < (z+r*x+s*y)+R*k by
    linarith [mul_nonneg b p])
  nlinarith only [iden,m,a,sq_nonneg (x-r*z),sq_nonneg (y-s*z),sq_nonneg (r*y-s*x)]

theorem exposes (r s k x y z d t : ℝ) (hk : k^2=1+r^2+s^2) (p : 1 ≤ k)
    (hx : x=r*z) (hy : y=s*z) (hd : 0 < d) (ht : 0 ≤ t)
    (hz : (5+t)*d < k*z) :
    t*d < z-5*d+r*x+s*y-5*(k-1)*d := by
  have v := mul_lt_mul_of_pos_left hz (show 0<k by linarith)
  have u := mul_nonneg (sub_nonneg.mpr p) (mul_nonneg ht hd.le)
  rw [hx,hy]
  nlinarith only [v,u,congrArg (fun v => v*z) hk]

/-- Affine loss support. It is the residual coefficient that multiplies
    one shared pole perturbation. -/
theorem sharedPole (a b e w h : ℝ) (l : -(h*w) ≤ e) (u : e ≤ h*w) :
    a*e-b*e ≤ |a-b| * (h*w) := by
  rw [← sub_mul]
  rcases le_total 0 (a-b) with s|s
  · rw [abs_of_nonneg s]
    exact mul_le_mul_of_nonneg_left u s
  · rw [abs_of_nonpos s]
    nlinarith [mul_le_mul_of_nonpos_left l s]

theorem dualTransfer (z x y a b t : ℝ) (hx : x ≤ 0) (hy : y ≤ 0)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (cert : z-a*x-b*y ≤ t) :
    z ≤ t := by
  linarith [mul_nonpos_of_nonneg_of_nonpos ha hx,mul_nonpos_of_nonneg_of_nonpos hb hy]

theorem quadLower (u v : ℝ) :
    (1-(u+v)/2)^4 - (1-(u+v)/2)^2*(u-v)^2/2 ≤ ((1-u)*(1-v))^2 := by
  have i : ((1-u)*(1-v))^2 - ((1-(u+v)/2)^4 - (1-(u+v)/2)^2*(u-v)^2/2)
            = ((u-v)^2/4)^2 := by ring
  linarith [sq_nonneg ((u-v)^2/4)]

theorem tangent4 (x y : ℝ) : y^4+4*y^3*(x-y) ≤ x^4 := by
  have e : x^4-(y^4+4*y^3*(x-y))=(x-y)^2*((x+y)^2+2*y^2) := by ring
  have h := mul_nonneg (sq_nonneg (x-y)) (show 0 ≤ (x+y)^2+2*y^2 by positivity)
  linarith

theorem orderLoss {X : Type} (f : X → ℝ) (x y : X) (a : ℝ) :
    a+f x+f y=a+f y+f x := by ring

theorem commonCode {X R : Type} (get : X → R) (label : X → Bool) (u v : X)
    (hc : get u=get v) (hl : label u≠label v) :
    ¬∃ d : R → Bool, ∀ z, d (get z)=label z := by
  rintro ⟨d,h⟩
  apply hl
  rw [← h u,← h v,hc]
end Coupled45
#print axioms Coupled45.heightCap
#print axioms Coupled45.slope
#print axioms Coupled45.tilt
#print axioms Coupled45.supported
#print axioms Coupled45.exposes
#print axioms Coupled45.sharedPole
#print axioms Coupled45.dualTransfer
#print axioms Coupled45.quadLower
#print axioms Coupled45.tangent4
#print axioms Coupled45.orderLoss
#print axioms Coupled45.commonCode
