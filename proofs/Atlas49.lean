import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Atlas49
open Finset
set_option autoImplicit false

variable {I : Type} [Fintype I]

theorem convexUpper (w f : I → ℝ) (R : ℝ) (hw : ∀ i, 0 ≤ w i)
    (hs : ∑ i, w i = 1) (h : ∀ i, f i ≤ R) : ∑ i, w i * f i ≤ R := by
  calc
    _ ≤ ∑ i, w i * R := sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (h i) (hw i)
    _ = R := by rw [← sum_mul, hs, one_mul]

/-- The same unit projection can be used after positive homogeneous mixing. -/
theorem positiveRatio (w n d : I → ℝ) (R : ℝ) (hw : ∀ i, 0 ≤ w i)
    (hd : 0 < ∑ i, w i * d i) (h : ∀ i, n i ≤ R * d i) :
    (∑ i, w i * n i) / (∑ i, w i * d i) ≤ R := by
  apply (div_le_iff₀ hd).mpr
  rw [mul_sum]
  apply sum_le_sum
  intro i _
  rw [mul_left_comm R]
  exact mul_le_mul_of_nonneg_left (h i) (hw i)

theorem variance (w f : I → ℝ) (m R : ℝ) (hw : ∀ i, 0 ≤ w i)
    (hs : ∑ i, w i = 1) (hm : ∑ i, w i * f i = m)
    (hf : ∀ i, f i ^ 2 ≤ R ^ 2) :
    ∑ i, w i * (f i - m)^2 ≤ R^2 := by
  have h := convexUpper w (fun i => f i^2) (R^2) hw hs hf
  have eq : ∑ i, w i * (f i - m)^2 =
      ∑ i, w i * f i^2 - (∑ i, w i * f i) * (2*m) + (∑ i, w i)*m^2 := by
    rw [sum_mul, sum_mul, ← sum_sub_distrib, ← sum_add_distrib]
    apply sum_congr rfl
    intro i _
    ring
  rw [eq, hs, hm]
  nlinarith [sq_nonneg m]

/-- Covariance correction, in one arbitrary projection.
    l may already have had any common log-slope subtracted. -/
theorem covariance (w f l : I → ℝ) (m R H : ℝ) (hw : ∀ i, 0 ≤ w i)
    (hs : ∑ i, w i = 1) (hm : ∑ i, w i * f i = m)
    (hf : ∀ i, f i ^ 2 ≤ R ^ 2) (hl : ∀ i, l i ^ 2 ≤ H ^ 2) :
    (∑ i, w i * (f i - m) * l i)^2 ≤ (R*H)^2 := by
  have ha := variance w f m R hw hs hm hf
  have hb := convexUpper w (fun i => l i^2) (H^2) hw hs hl
  rw [mul_pow]
  apply le_trans (b := (∑ i, w i * (f i - m)^2) * ∑ i, w i * l i^2)
  · apply sum_sq_le_sum_mul_sum_of_sq_eq_mul
    · intro i _
      exact mul_nonneg (hw i) (sq_nonneg _)
    · intro i _
      exact mul_nonneg (hw i) (sq_nonneg _)
    · intro i _
      ring
  · exact mul_le_mul ha hb (sum_nonneg fun i _ => mul_nonneg (hw i) (sq_nonneg _)) (sq_nonneg _)

theorem jetBound (w f l g : I → ℝ) (m R H B : ℝ) (hw : ∀ i, 0 ≤ w i)
    (hs : ∑ i, w i = 1) (hm : ∑ i, w i * f i = m)
    (hf : ∀ i, f i ^ 2 ≤ R ^ 2) (hl : ∀ i, l i ^ 2 ≤ H ^ 2)
    (hg : ∀ i, g i ≤ B) (hR : 0 ≤ R) (hH : 0 ≤ H) :
    (∑ i, w i * g i) + (∑ i, w i * (f i - m) * l i) ≤ B+R*H := by
  apply add_le_add (convexUpper w g B hw hs hg)
  have h := covariance w f l m R H hw hs hm hf hl
  have h0 := mul_nonneg hR hH
  by_contra! bad
  nlinarith

theorem commonSlope (w f l : I → ℝ) (m b : ℝ)
    (hs : ∑ i, w i = 1) (hm : ∑ i, w i * f i = m) :
    ∑ i, w i * (f i - m) * (l i - b) = ∑ i, w i * (f i - m) * l i := by
  simp_rw [mul_sub _ (l _) b]
  rw [sum_sub_distrib, ← sum_mul]
  have t : ∑ i, w i * (f i - m) = 0 := by
    simp_rw [mul_sub]
    rw [sum_sub_distrib, ← sum_mul, hs, hm, one_mul, sub_self]
  rw [t, zero_mul, sub_zero]

theorem separation (x y z e : ℝ) (hx : |x-z| ≤ e) (hy : |y-z| ≤ e) :
    |x-y| ≤ 2*e := by
  rcases abs_le.mp hx with ⟨a,b⟩
  rcases abs_le.mp hy with ⟨c,d⟩
  apply abs_le.mpr
  constructor <;> linarith

theorem conicContact (A B C D s t r : ℝ) (hs : 0 ≤ s) (ht : 0 ≤ t)
    (hg : r ≤ s+t) (hr : t ≤ r) (hc : 0 ≤ C)
    (h0 : 0 ≤ A+C*r) (h1 : C ≤ B) (h2 : C ≤ B+D*r) :
    0 ≤ A+B*s+C*t+D*s*t := by
  have k : C ≤ B+D*t := by
    rcases le_total 0 D with u|u
    · linarith [mul_nonneg u ht]
    · linarith [mul_nonpos_of_nonpos_of_nonneg u (sub_nonneg.mpr hr)]
  nlinarith [mul_nonneg hs (sub_nonneg.mpr k),mul_nonneg hc (sub_nonneg.mpr hg)]

end Atlas49
#print axioms Atlas49.convexUpper
#print axioms Atlas49.positiveRatio
#print axioms Atlas49.variance
#print axioms Atlas49.covariance
#print axioms Atlas49.jetBound
#print axioms Atlas49.commonSlope
#print axioms Atlas49.separation
#print axioms Atlas49.conicContact
