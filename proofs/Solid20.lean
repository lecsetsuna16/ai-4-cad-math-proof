import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Real.Archimedean
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Solid20
set_option autoImplicit false
noncomputable section

theorem observation {N W q l u : ℝ} (hw : 0 < W) :
    (l ≤ N / W - q ∧ N / W - q ≤ u) ↔
    ((q + l) * W ≤ N ∧ N ≤ (q + u) * W) := by
  rw [← le_div_iff₀ hw, ← div_le_iff₀ hw]
  constructor <;> rintro ⟨a,b⟩ <;> constructor <;> linarith

theorem homogeneous {n w n₀ w₀ : ℝ} (hw : 0 < w) (h₀ : 0 < w₀) :
    n/w - n₀/w₀ = (n*w₀-n₀*w)/(w*w₀) := by
  apply (eq_div_iff (mul_pos hw h₀).ne').mpr
  rw [sub_mul, ← mul_assoc, div_mul_cancel₀ n hw.ne', mul_comm w w₀,
      ← mul_assoc, div_mul_cancel₀ n₀ h₀.ne']

theorem plane {x y z d a b c t : ℝ} (hd : 0 < d)
    (h : x*x+y*y+z*z ≤ (t*d)*(t*d)) :
    2*(x*a+y*b+z*c) ≤ d*(a*a+b*b+c*c+t*t) := by
  apply le_of_mul_le_mul_left _ hd
  nlinarith only [h, sq_nonneg (x-d*a), sq_nonneg (y-d*b), sq_nonneg (z-d*c)]

theorem whole_cell {I : Type} (s : Finset I) (x y z d w : I → ℝ)
    (t a b c : ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i) (hd : ∀ i ∈ s, 0 < d i)
    (hD : 0 < ∑ i ∈ s, w i*d i)
    (ha : (∑ i ∈ s, w i*x i) = a*(∑ i ∈ s, w i*d i))
    (hb : (∑ i ∈ s, w i*y i) = b*(∑ i ∈ s, w i*d i))
    (hc : (∑ i ∈ s, w i*z i) = c*(∑ i ∈ s, w i*d i))
    (cert : ∀ i ∈ s, x i*x i+y i*y i+z i*z i ≤ (t*d i)*(t*d i)) :
    a*a+b*b+c*c ≤ t*t := by
  have step : ∀ i ∈ s,
      w i*x i*(2*a)+w i*y i*(2*b)+w i*z i*(2*c) ≤
      w i*d i*(a*a+b*b+c*c+t*t) := by
    intro i hi
    have p := plane (a:=a) (b:=b) (c:=c) (hd i hi) (cert i hi)
    calc
      _ = w i*(2*(x i*a+y i*b+z i*c)) := by ring
      _ ≤ w i*(d i*(a*a+b*b+c*c+t*t)) := mul_le_mul_of_nonneg_left p (hw i hi)
      _ = _ := by ring
  have h := Finset.sum_le_sum step
  simp only [Finset.sum_add_distrib, ← Finset.sum_mul, ha, hb, hc] at h
  apply le_of_mul_le_mul_left _ hD
  nlinarith only [h]

theorem subtract_two {e m n a b r s l u v : ℝ}
    (h : |e - a*r - b*s| ≤ l)
    (hm : |r-m| ≤ u) (hn : |s-n| ≤ v) :
    |e - a*m - b*n| ≤ l + |a| * u + |b| * v := by
  have am := mul_le_mul_of_nonneg_left hm (abs_nonneg a)
  have bn := mul_le_mul_of_nonneg_left hn (abs_nonneg b)
  rw [← abs_mul] at am bn
  rw [abs_le] at am bn h ⊢
  constructor <;> linarith

theorem no_vacuity {X : Type} (same : X → Prop) (T : X → ℝ) (cap : ℝ)
    (h : ∃ x, same x) (p : ∀ x, same x → T x ≤ cap) :
    ∃ x, same x ∧ T x ≤ cap := by
  obtain ⟨x,hx⟩ := h
  exact ⟨x,hx,p x hx⟩
theorem joint_gap {X : Type} (f : X → ℝ) (P Q : X → Prop)
    {cap lo : ℝ} (lt : cap < lo)
    (nonempty : ∃ x, P x ∧ Q x)
    (good : ∀ x, P x → Q x → f x ≤ cap)
    (left : ∃ x, P x ∧ lo ≤ f x) (right : ∃ x, Q x ∧ lo ≤ f x)
    (bp : BddAbove {t | ∃ x, P x ∧ f x = t})
    (bq : BddAbove {t | ∃ x, Q x ∧ f x = t}) :
    sSup {t | ∃ x, (P x ∧ Q x) ∧ f x = t} <
        min (sSup {t | ∃ x, P x ∧ f x = t}) (sSup {t | ∃ x, Q x ∧ f x = t}) := by
  obtain ⟨x,hx⟩ := nonempty
  obtain ⟨a,ha,al⟩ := left
  obtain ⟨b,hb,bl⟩ := right
  have top : sSup {t | ∃ z, (P z ∧ Q z) ∧ f z = t} ≤ cap := by
    refine csSup_le ?_ ?_
    · exact ⟨f x, x, hx, rfl⟩
    rintro _ ⟨z,⟨p,q⟩,rfl⟩
    exact good z p q
  exact lt_of_lt_of_le (lt_of_le_of_lt top lt)
    (le_min (le_trans al (le_csSup bp ⟨a,ha,rfl⟩)) (le_trans bl (le_csSup bq ⟨b,hb,rfl⟩)))
end
end Solid20

#print axioms Solid20.observation
#print axioms Solid20.homogeneous
#print axioms Solid20.plane
#print axioms Solid20.whole_cell
#print axioms Solid20.subtract_two
#print axioms Solid20.no_vacuity
#print axioms Solid20.joint_gap
