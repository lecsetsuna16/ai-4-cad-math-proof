import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/- Finite algebraic core only. The geometric hypotheses are external. -/
namespace Jets51

-- Coordinates in a shared orthonormal frame (tangent, conormal).
theorem splitResidual (a b c x y : ℝ) :
    (a*x+b*y)^2 + (b*x+c*y-(a+c)*y)^2 = (a^2+b^2)*(x^2+y^2) := by
  ring

theorem sharedDerivative (a b c x y : ℝ) (ha : a=0) (hb : b=0) :
    (a*x+b*y)^2 + (b*x+c*y)^2 = (a+c)^2*y^2 := by
  rw [ha,hb]
  ring

theorem traceTest (a b c : ℝ) (ha : a=0) (hb : b=0) :
    a+c=0 ↔ a=0 ∧ b=0 ∧ c=0 := by
  simp [ha,hb]

-- Symmetric form under an arbitrary change of the two parameter coordinates.
def form (a b c x y : ℝ) := a*x^2+2*b*x*y+c*y^2
theorem pullback (a b c r s t u x y : ℝ) :
    form a b c (r*x+s*y) (t*x+u*y) =
      form (form a b c r t) (a*r*s+b*(r*u+s*t)+c*t*u) (form a b c s u) x y := by
  unfold form
  ring

theorem orientation (a b c d k : ℝ) (hp : 0 < a*d-b*c) (hs : 0<k) :
    0 < (a*k)*(d*k) - (b*k)*(c*k) := by
  rw [show (a*k)*(d*k) - (b*k)*(c*k)=(a*d-b*c)*(k*k) by ring]
  exact mul_pos hp (mul_pos hs hs)

-- Projection on a common normal cancels the two terms from denominator derivatives.
theorem normalQuotient (w f z wi wj wij ni nj nij : ℝ)
    (h : nij=w*z+wi*nj+wj*ni+wij*f) (hi : ni=0) (hj : nj=0) :
    w*nij-(w*f)*wij=w^2*z := by
  rw [h,hi,hj]
  ring

-- One mixed component of a second jet after composition; associative through order two.
theorem compose2 (a b c u v r s x y : ℝ) :
    (a*(b*c)+0) = (a*b)*c ∧
    a*(b*x+v*r*s) + u*(b*r)*(b*s) = (a*b)*x + (a*v+u*b^2)*r*s ∧
    a*(b*y+v*c^2)+u*(b*c)^2=(a*b)*y+(a*v+u*b^2)*c^2 := by
  constructor
  · ring
  constructor <;> ring

theorem typedGap (h d k : ℝ) (hh : 0<h)
    (lower : (12:ℝ)/25*d ≤ k) (upper : k ≤ d/2) :
    (d≤h → k < 3*h/4) ∧ (2*h≤d → 3*h/4 < k) := by
  constructor <;> intro hd <;> linarith

-- A difference interval of width strictly less than the promise gap cannot meet both.
theorem noCommonBox (h x y p q a b : ℝ)
    (hx : x-p≤a) (hy : q-y≤b)
    (gap : a+b<h) (hit : x-y≥2*h) (ok : p-q≤h) : False := by
  linarith

-- The equal-width borderline works with at least one excluded endpoint.
theorem halfOpenGap (h x y p q a b : ℝ)
    (hx : x-p<a) (hy : q-y≤b)
    (gap : a+b≤h) (hit : x-y≥2*h) (ok : p-q≤h) : False := by
  linarith

-- Opposed mixed terms are invisible to trace even when the tangent direction agrees.
theorem mixedBlind (b : ℝ) (hb : 0 < b) :
    form 0 b 0 1 0 = form 0 (-b) 0 1 0 ∧
    form 0 b 0 1 1 > form 0 (-b) 0 1 1 := by
  unfold form
  constructor
  · ring
  · linarith

end Jets51

#print axioms Jets51.splitResidual
#print axioms Jets51.sharedDerivative
#print axioms Jets51.traceTest
#print axioms Jets51.pullback
#print axioms Jets51.orientation
#print axioms Jets51.normalQuotient
#print axioms Jets51.compose2
#print axioms Jets51.typedGap
#print axioms Jets51.noCommonBox
#print axioms Jets51.halfOpenGap
#print axioms Jets51.mixedBlind
