import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Bands28
set_option autoImplicit false

-- Exact quotient on an observed difference space. No box widened here.
theorem invisible_iff {V I : Type} [AddCommGroup V] (a : I → V →+ ℝ) (c : V →+ ℝ) :
    (∀ h : V, (∀ i, a i h = 0) → c h = 0) ↔
    (∀ x y : V, (∀ i, a i x = a i y) → c x = c y) := by
  constructor
  · intro k x y h
    have hx := k (x-y) (fun i => by rw [map_sub, h, sub_self])
    rwa [map_sub, sub_eq_zero] at hx
  · intro h x hx
    have z := h x 0 (fun i => by rw [hx, map_zero])
    rwa [map_zero] at z

-- Shared intercept and slope in the two nuisance channels.
theorem shared_mask (z w p q a b r s m y e k : ℝ) :
    m-y+k*e+r*z+s*w =
    (1+a*z+b*w)*m-(y-p*z-q*w)+k*e+
    (r-p-a*m)*z+(s-q-b*m)*w := by ring

-- Closed error and both parities of a half-integer cut are allowed.
theorem normalized {m y a e r f t lam E : ℝ}
    (lp : 0 < lam) (fact : f-t = lam*(m-y+a*e)+r)
    (err : |r| ≤ lam*E) :
    (t ≤ f → y ≤ m+a*e+E) ∧ (f ≤ t → m+a*e-E ≤ y) := by
  obtain ⟨l,h⟩ := abs_le.mp err
  constructor
  · intro H
    by_contra! bad
    linarith [mul_pos lp (sub_pos.mpr bad)]
  · intro H
    by_contra! bad
    linarith [mul_pos lp (sub_pos.mpr bad)]

-- A common denominator for BOTH gains is essential.
theorem shared_gap {k l a b g c : ℝ} (hp : 0 < c) (la : c*k = a) (lb : c*l = b)
    (h : c*g ≤ b-a) : g ≤ l-k := by
  by_contra! bad
  linarith [mul_pos hp (sub_pos.mpr bad)]

theorem certified_fail {l x u v e y r s h : ℝ}
    (gain : u < v) (sep : r+s < h) (cut : x ≤ l-h)
    (lo : l+u*e-r ≤ y) (hi : y ≤ x+v*e+s) : 0 < e := by
  by_contra! neg
  linarith [mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr gain.le) neg]

theorem certified_pass {l x u v e y r s h : ℝ}
    (gain : u < v) (sep : r+s < h) (cut : l+h ≤ x)
    (hi : y ≤ l+u*e+r) (lo : x+v*e-s ≤ y) : e < 0 := by
  by_contra! neg
  linarith [mul_nonneg (sub_nonneg.mpr gain.le) neg]

theorem certified_review {l r x z a b c d e y h p q w t g G : ℝ}
    (pos : 0 < G) (width : r-l ≤ w) (first : l-h-t ≤ x) (last : z ≤ r+h+t)
    (gain₁ : G ≤ c-b) (gain₂ : G ≤ d-a)
    (band₁ : l+a*e-p ≤ y) (band₂ : y ≤ r+b*e+p)
    (band₃ : x+c*e-q ≤ y) (band₄ : y ≤ z+d*e+q)
    (margin : w+t+h+p+q < G*g) (gp : 0 < g) : |e| < g := by
  rw [abs_lt]
  constructor
  · by_contra! neg
    linarith [mul_le_mul_of_nonneg_left neg (le_trans pos.le gain₂),
              mul_le_mul_of_nonneg_right gain₂ gp.le]
  · by_contra! neg
    linarith [mul_le_mul_of_nonneg_left neg (le_trans pos.le gain₁),
              mul_le_mul_of_nonneg_right gain₁ gp.le]

-- Correlation inherited from one original control box, not two independent ranges.
theorem joint_budget {z w B : ℝ} (p : |z+w| ≤ B) (q : |z-w| ≤ B) :
    |z|+|w| ≤ B := by
  obtain ⟨p₁,p₂⟩ := abs_le.mp p
  obtain ⟨q₁,q₂⟩ := abs_le.mp q
  rcases le_total 0 z with h|h <;> rcases le_total 0 w with k|k
  · rw [abs_of_nonneg h, abs_of_nonneg k]; linarith
  · rw [abs_of_nonneg h, abs_of_nonpos k]; linarith
  · rw [abs_of_nonpos h, abs_of_nonneg k]; linarith
  · rw [abs_of_nonpos h, abs_of_nonpos k]; linarith

theorem support {z w a b C B : ℝ} (p : |z|+|w| ≤ B) (q : |a| ≤ C) (r : |b| ≤ C) :
    |a*z+b*w| ≤ C*B := by
  apply le_trans (abs_add_le _ _)
  rw [abs_mul, abs_mul]
  linarith [mul_le_mul_of_nonneg_right q (abs_nonneg z),
            mul_le_mul_of_nonneg_right r (abs_nonneg w),
            mul_le_mul_of_nonneg_left p (le_trans (abs_nonneg a) q)]

-- Any normalized observation in this slope interval respects a simultaneous crossing.
theorem between {k a b y z e h : ℝ}
    (left : a ≤ k) (right : k ≤ b) (gap : (b-a)*|h| < z-y) :
    let mid := (y+z)/2 + (a+b)/2*h
    y-k*e < mid-k*(e+h) ∧ mid-k*(e+h) < z-k*e := by
  dsimp
  have d : |((a+b)/2-k)*h| < (z-y)/2 := by
    rw [abs_mul]
    have r : |(a+b)/2-k| ≤ (b-a)/2 := by rw [abs_le]; constructor <;> linarith
    linarith [mul_le_mul_of_nonneg_right r (abs_nonneg h)]
  obtain ⟨d₁,d₂⟩ := abs_lt.mp d
  constructor <;> linarith

-- The obstruction after multiplying the C1 polynomial identity by (3+u)^2.
theorem pole (a b : ℝ) :
    let x : ℝ := -3
    let d := 3+x
    let v := 4*x+2*a*x*(1-x)*d
    (b-x*a)*d^2 ≠ v*(d-v)/16 := by
  dsimp
  intro h
  ring_nf at h
  linarith

-- Promised inputs only. The nearest second cut is at most t/2 from the midpoint.
theorem promise_hi {g l r x a b e y p q w t G : ℝ}
    (gp : 0 < g) (pos : 0 < G) (order : G ≤ b-a)
    (hyp : e ≤ -g ∨ g ≤ e)
    (lo : l+a*e-p ≤ y) (hi : y ≤ x+b*e+q)
    (width : r-l ≤ 2*w) (near : x ≤ (l+r+t)/2)
    (sep : w+t/2+p+q < G*g) : g ≤ e := by
  rcases hyp with h|h
  · exfalso
    linarith [mul_le_mul_of_nonneg_left h (le_trans pos.le order),
              mul_le_mul_of_nonneg_right order gp.le]
  · exact h

theorem promise_lo {g l r x a b e y p q w t G : ℝ}
    (gp : 0 < g) (pos : 0 < G) (order : G ≤ b-a)
    (hyp : e ≤ -g ∨ g ≤ e)
    (hi : y ≤ r+a*e+p) (lo : x+b*e-q ≤ y)
    (width : r-l ≤ 2*w) (near : (l+r-t)/2 ≤ x)
    (sep : w+t/2+p+q < G*g) : e ≤ -g := by
  rcases hyp with h|h
  · exact h
  · exfalso
    linarith [mul_le_mul_of_nonneg_left h (le_trans pos.le order),
              mul_le_mul_of_nonneg_right order gp.le]

#print axioms Bands28.promise_hi
#print axioms Bands28.promise_lo
#print axioms Bands28.invisible_iff
#print axioms Bands28.shared_mask
#print axioms Bands28.normalized
#print axioms Bands28.shared_gap
#print axioms Bands28.certified_fail
#print axioms Bands28.certified_pass
#print axioms Bands28.certified_review
#print axioms Bands28.joint_budget
#print axioms Bands28.support
#print axioms Bands28.between
#print axioms Bands28.pole
end Bands28
