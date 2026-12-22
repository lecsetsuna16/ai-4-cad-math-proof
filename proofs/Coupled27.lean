import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Coupled27
set_option autoImplicit false

-- Same parameter vector in both channels. e is the task residual.
theorem sheet (x y z u d : ℝ) :
    x*u + y*u*(2*u+d) + z*(u+d) =
    5*u + 2*d + u*(x+2*y+z-5) - 2*u*(1-u)*y + (z-2+u*y)*d := by ring

-- Sound projection into one halfspace, using only one-sided soundness.
theorem cut_hi {a x y c t h r w : ℝ}
    (ha : 0 < a) (scale : t-h = a*(c+x-y)+r)
    (err : |r| ≤ a*w) (high : h ≤ t) : y ≤ c+x+w := by
  have h₁ := (abs_le.mp err).2
  by_contra! bad
  linarith [mul_pos ha (sub_pos.mpr bad)]

theorem cut_lo {a x y c t h r w : ℝ}
    (ha : 0 < a) (scale : t-h = a*(c+x-y)+r)
    (err : |r| ≤ a*w) (low : t ≤ h) : c+x-w ≤ y := by
  have h₁ := (abs_le.mp err).1
  by_contra! bad
  linarith [mul_pos ha (sub_pos.mpr bad)]

-- Two signed observations on a single candidate force a decision.
theorem force_bad {u v l r e y s t : ℝ}
    (sep : u < v) (buffer : r+t < l-s)
    (first : l+u*e-s ≤ y) (second : y ≤ r+v*e+t) : 0 < e := by
  by_contra! neg
  linarith [mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr sep.le) neg]

theorem force_good {u v l r e y s t : ℝ}
    (sep : u < v) (buffer : l+s < r-t)
    (first : y ≤ l+u*e+s) (second : r+v*e-t ≤ y) : e < 0 := by
  by_contra! neg
  linarith [mul_nonneg (sub_nonneg.mpr sep.le) neg]

-- Review is legal only when both boundaries are strictly excluded.
theorem inside {u v c d i j a b y e g s t : ℝ}
    (lift : u < v) (rise : c < d)
    (lo₁ : a+u*e-s ≤ y) (hi₂ : y ≤ b+v*e+t)
    (spread : b-a+s+t < (v-u)*g)
    (lo₂ : i+d*e-t ≤ y) (hi₁ : y ≤ j+c*e+s)
    (span : j-i+s+t < (d-c)*g) : |e| < g := by
  rw [abs_lt]
  constructor
  · by_contra! neg
    linarith [mul_le_mul_of_nonneg_left neg (sub_nonneg.mpr lift.le)]
  · by_contra! neg
    linarith [mul_le_mul_of_nonneg_left neg (sub_nonneg.mpr rise.le)]

-- Each affine functional is below the threshold error; apply dual weights by induction.
theorem dual_step {f x t w s : ℝ} (old : |f| ≤ s) (slab : |x| ≤ t) :
    |f+w*x| ≤ s+|w| * t := by
  apply le_trans (abs_add_le _ _)
  rw [abs_mul]
  exact add_le_add old (mul_le_mul_of_nonneg_left slab (abs_nonneg w))

-- One measurement row can be kept fixed while the task changes.
theorem null_shift (x y z u v h : ℝ) :
    let a := 2-u-v
    ((x+a*h-2*h)*u+(y+h)*u*(u+v)+z*v = x*u+y*u*(u+v)+z*v) ∧
    ((x+a*h-2*h)+2*(y+h)+z = x+2*y+z+a*h) := by
  dsimp
  constructor <;> ring

-- A two-dimensional restriction chosen to make every informative direction
-- lie in a short interval. The residual (u-v)^2 term has the helpful sign.
theorem subfamily (u v y e : ℝ) :
    let t := (3*u+2*v)/5
    let a := (9*u+v)/10
    let c := 2*a-u*(u+v)
    ((3-9*y/5+9*e/10)*u + u*(u+v)*y + (2-y/5+e/10)*v =
      5*t + a*e - c*y) ∧
    c = 2*(1-t)*a + (2/25)*(u-v)^2 := by
  dsimp
  constructor <;> ring

-- When the gain is too large there can be no cut near the work order.
theorem no_switch {a c t f : ℝ}
    (ap : 0 < a) (ah : a ≤ 1)
    (big : 101*c < 20*a)
    (model : 2*(1-t)*a ≤ c)
    (base : 5*t - 1/10000000 - c/100 ≤ f) :
    9/2 < f := by
  have r : 91/101 < t := by
    by_contra! H
    linarith [mul_le_mul_of_nonneg_right H ap.le]
  linarith

-- Place a common crossing source strictly between two same-row sources
-- for every effective normalized observation y - k*e.
theorem simultaneous {k y z e h : ℝ}
    (a : 1/2 ≤ k) (b : k ≤ 101/20)
    (gap : 91/20 * |h| < z-y) :
    let m := (y+z)/2 + 111/40*h
    y-k*e < m-k*(e+h) ∧ m-k*(e+h) < z-k*e := by
  dsimp
  have d : |(111/40-k)*h| < (z-y)/2 := by
    rw [abs_mul]
    have c : |111/40-k| ≤ 91/40 := by rw [abs_le]; constructor <;> linarith
    linarith [mul_le_mul_of_nonneg_right c (abs_nonneg h)]
  obtain ⟨d₁,d₂⟩ := abs_lt.mp d
  constructor <;> linarith

#print axioms Coupled27.subfamily
#print axioms Coupled27.no_switch
#print axioms Coupled27.simultaneous
#print axioms Coupled27.sheet
#print axioms Coupled27.cut_hi
#print axioms Coupled27.cut_lo
#print axioms Coupled27.force_bad
#print axioms Coupled27.force_good
#print axioms Coupled27.inside
#print axioms Coupled27.dual_step
#print axioms Coupled27.null_shift
end Coupled27
