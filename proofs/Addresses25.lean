import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Algebraic kernel only. Geometry, node selection and computational enclosures
are checked separately. No quantifier over untrusted answer histories. -/
namespace Addresses25
set_option autoImplicit false

-- Both models below send the same code at every point in the list.
theorem between_codes {X A Y : Type} [LinearOrder Y]
    (f : A → X → ℝ) (code : ℝ → Y) (mon : Monotone code)
    (a b z : X) (pool : A → Prop)
    (same : ∀ i, pool i → code (f i a) = code (f i b))
    (inside : ∀ i, pool i →
      (f i a ≤ f i z ∧ f i z ≤ f i b) ∨ (f i b ≤ f i z ∧ f i z ≤ f i a)) :
    ∀ i, pool i → code (f i a) = code (f i z) := by
  intro i h
  have e := same i h
  rcases inside i h with ⟨l,r⟩ | ⟨l,r⟩
  · exact le_antisymm (mon l) ((mon r).trans e.ge)
  · exact le_antisymm (e.le.trans (mon l)) (mon r)

-- A two-mode perturbation leaves this entire slice unchanged.
theorem slice_kill (a b w d y : ℝ) (nz : b ≠ 0) :
    (y + d * (a - (a / b) * b)) / w = y / w := by
  rw [div_mul_cancel₀ a nz, sub_self, mul_zero, add_zero]

-- Reconstruct a target scalar from two strips; the coefficients can be signed.
theorem two_strips (f h f₁ f₂ h₁ h₂ y₁ y₂ l m : ℝ)
    (rep : f-h = l*(f₁-h₁) + m*(f₂-h₂))
    (e₁ : |f₁-y₁| ≤ 1/2) (e₂ : |f₂-y₂| ≤ 1/2) :
    |f - (h+l*(y₁-h₁)+m*(y₂-h₂))| ≤ (|l|+|m|)/2 := by
  have e : f - (h+l*(y₁-h₁)+m*(y₂-h₂)) = l*(f₁-y₁) + m*(f₂-y₂) := by
    linarith
  rw [e]
  apply le_trans (abs_add_le _ _)
  rw [abs_mul, abs_mul]
  linarith [mul_le_mul_of_nonneg_left e₁ (abs_nonneg l),
    mul_le_mul_of_nonneg_left e₂ (abs_nonneg m)]

-- An address whose ideal displacement is unchanged cannot separate a good
-- substitute from the actual bad source. Each address may have a different good substitute.
theorem singleton_obstruction {X A Y : Type} (ans : X → A → Y) (good : X → Prop)
    (pool : A → Prop) (bad : X) (no : ¬good bad)
    (family : ∀ i, pool i → ∃ x, good x ∧ ans x i = ans bad i) :
    ¬ ∃ i, pool i ∧ ∀ x, ans x i = ans bad i → (good x ↔ good bad) := by
  rintro ⟨i,h,H⟩
  obtain ⟨x,k,e⟩ := family i h
  exact no ((H x e).mp k)

-- For odd b=2a+1, changing b by 2s with s=2^(k-2) toggles the bit of weight 4s.
theorem square_lift (a t : ℤ) :
    (2*a+1+4*t)^2 - (2*a+1)^2 = 8*t*(1+2*(a+t)) := by ring

theorem chord (x : ℝ) (l : 3 ≤ x) (u : x ≤ 4) :
    7*x^3 ≤ 37*x^2-144 := by
  have v := mul_nonneg (mul_nonneg (sub_nonneg.mpr l) (sub_nonneg.mpr u))
    (show 0 ≤ 7*x+12 by linarith)
  linarith

-- Reciprocal thresholds sharing a cell of width w.
theorem pair_axis (x y w : ℝ) (x₀ : 3 ≤ x) (x₁ : x ≤ 4) (y₀ : 3 ≤ y) (y₁ : y ≤ 4)
    (wp : 0 ≤ w) (h : 5*(y-x) ≤ 2*w*(x*y)) :
    35*(y^2-x^2) ≤ 2*w*(37*(x^2+y^2)-288) := by
  have p := mul_nonneg (sq_nonneg (y-x)) (show 0 ≤ x+y by linarith)
  have q : 7*x*y*(x+y) ≤ 37*(x^2+y^2)-288 := by
    linarith [chord x x₀ x₁,chord y y₀ y₁]
  have h₁ := mul_le_mul_of_nonneg_right h (show 0 ≤ 7*(x+y) by linarith)
  have h₂ := mul_le_mul_of_nonneg_left q (show 0 ≤ 2*w by linarith)
  linarith

-- A threshold-straddling cell has strict width below 1e-7 nm.
theorem square_14 (a b : ℝ) (a₀ : 4999/1000 ≤ a)
    (a₁ : a ≤ 5001/1000) (b₁ : b ≤ 5001/1000)
    (h : 35*(b^2-a^2) ≤ 2*(32/(9*16384^2))*(37*(a^2+b^2)-576)) :
    b-a < 1/10000000 := by
  by_contra! neg
  have pa := mul_nonneg (sub_nonneg.mpr a₁) (show 0 ≤ 5001/1000+a by linarith)
  have pb := mul_nonneg (sub_nonneg.mpr b₁) (show 0 ≤ 5001/1000+b by linarith)
  have c := mul_nonneg (sub_nonneg.mpr neg) (show 0 ≤ b+a by linarith)
  linarith

#print axioms Addresses25.between_codes
#print axioms Addresses25.slice_kill
#print axioms Addresses25.two_strips
#print axioms Addresses25.singleton_obstruction
#print axioms Addresses25.square_lift
#print axioms Addresses25.chord
#print axioms Addresses25.pair_axis
#print axioms Addresses25.square_14
end Addresses25
