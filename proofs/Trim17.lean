import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Topology.Order.IntermediateValue

/-! R17. Trimmed rational patch. No claims about CAD file parsing. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 1400000
namespace Trim17

def response (m t : ℝ) := (5/4)/(1+t)+4*t*m/(1+t)^2

theorem gain {t : ℝ} (h : 0 ≤ t) : 4*t/(1+t)^2 ≤ 1 := by
  rw [div_le_iff₀ (by positivity : 0 < (1+t)^2)]
  nlinarith [sq_nonneg (t-1)]

theorem radial {m x y : ℝ} (n : 0 ≤ m) (h : m ≤ 6/25)
    (p : 0 ≤ x) (q : x ≤ y) : response m y ≤ response m x := by
  have r : 0 ≤ y := p.trans q
  have nr : 0 < 1+y := by positivity
  have np : 0 < 1+x := by positivity
  have u : 0 ≤ 5/4*(1+x)*(1+y)-4*m*(1-x*y) := by
    linarith [mul_nonneg p r,mul_nonneg n (mul_nonneg p r)]
  unfold response
  field_simp
  linarith only [mul_nonneg (sub_nonneg.mpr q) u]

theorem angular {u v a b m : ℝ} (n : 0 ≤ m) (mag : m^2 = a^2+b^2) :
    a*(u^2-v^2)+b*(2*u*v) ≤ m*(u^2+v^2) := by
  have c : (a*(u^2-v^2)+b*(2*u*v))^2 ≤ (m*(u^2+v^2))^2 := by
    rw [mul_pow,mag]
    linarith only [sq_nonneg (a*(2*u*v)-b*(u^2-v^2))]
  nlinarith [show 0 ≤ m*(u^2+v^2) by positivity]

theorem full_bound {u v a b m G x : ℝ} (n : 0 ≤ m) (mag : m^2 = a^2+b^2)
    (top : m ≤ 6/25) (l : 0 ≤ G) (r : G ≤ 1)
    (p : 0 ≤ x) (q : x ≤ 4*(u^2+v^2)) :
    (5/4)/(1+4*(u^2+v^2)) + 16*G*(a*(u^2-v^2)+b*(2*u*v))/(1+4*(u^2+v^2))^2
      ≤ response m x := by
  apply le_trans _ (radial n top p q)
  unfold response
  apply add_le_add_left
  apply div_le_div_of_nonneg_right _ (sq_nonneg _)
  have z := mul_le_mul_of_nonneg_left (angular (u:=u) (v:=v) n mag) l
  linarith only [z,mul_le_mul_of_nonneg_right r
    (show 0 ≤ m*(u^2+v^2) by positivity)]

/-- Every unit response direction lifts to a real UV direction.
Handles the negative horizontal axis as well as the generic chart. -/
theorem lift {x y : ℝ} (unit : x^2+y^2 = 1) :
    ∃ u v : ℝ, u^2+v^2=1 ∧ u^2-v^2=x ∧ 2*u*v=y := by
  by_cases h : x = -1
  · have z : y = 0 := by rw [h] at unit; nlinarith
    exact ⟨0,1,by norm_num,by norm_num [h],by norm_num [z]⟩
  have p : 0 < (1+x)/2 := by
    have b : -1 ≤ x := by nlinarith [sq_nonneg y]
    exact by linarith [lt_of_le_of_ne b (Ne.symm h)]
  let u := Real.sqrt ((1+x)/2)
  have pos : 0 < u := Real.sqrt_pos.mpr p
  have su : u^2 = (1+x)/2 := Real.sq_sqrt p.le
  let v := y/(2*u)
  have uv : 2*u*v = y := by unfold v;field_simp
  have sv : v^2 = (1-x)/2 := by
    apply mul_left_cancel₀ (show 4*u^2 ≠ 0 by positivity)
    have z := congrArg (fun t : ℝ => t^2) uv
    dsimp at z
    linarith only [z,unit,congrArg (fun z : ℝ => z*x) su,su]
  exact ⟨u,v,by linarith,by linarith,uv⟩

/-- Two included slot-corner observations force some crossing on
each admitted surface, even when the sign of b is unknown. -/
theorem slot {a b : ℝ} (lo : 209/1000 ≤ a) :
    171/1000 ≤ 527/625*a+336/625*b ∨
    171/1000 ≤ 527/625*a-336/625*b := by
  by_cases k : 0 ≤ b
  · left;linarith
  · right;linarith

theorem impossible_pair {a : ℝ} :
    ¬ (16/25*a ≤ -(1/10) ∧ -(16/25)*a ≤ -(1/10)) := by
  rintro ⟨l,r⟩;linarith

end Trim17
end

#print axioms Trim17.gain
#print axioms Trim17.radial
#print axioms Trim17.angular
#print axioms Trim17.full_bound
#print axioms Trim17.lift
#print axioms Trim17.slot
#print axioms Trim17.impossible_pair
