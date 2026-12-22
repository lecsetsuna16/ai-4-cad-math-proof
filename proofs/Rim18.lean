import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Topology.Order.Compact
import Mathlib.Topology.Order.IntermediateValue

/-! R18. Threshold transport, not monotonicity of the height.
F is the homogeneous numerator relative to a fixed level. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 800000
namespace Rim18

theorem cancel (r a f g t : ℝ) :
    r*(10*r+2*a*r+g-16*t*r*(1+4*r^2))
     -2*((5/4)*(1+4*r^2)+a*r^2+f-t*(1+4*r^2)^2)
     = -5/2+2*t*(1-16*r^4)+(r*g-2*f) := by ring

/-- One-sided derivative condition written with only a local upper
bound on the secants. Includes a possible outer endpoint. -/
def upperSlope (L x f' : ℝ) (f : ℝ → ℝ) :=
  ∀ e : ℝ, 0 < e → ∃ d : ℝ, 0 < d ∧ ∀ y, L ≤ y → y < x → x-y < d →
    (f x-f y)/(x-y) < f'+e

theorem better_left {x L g : ℝ} {f : ℝ → ℝ}
    (p : 0 < L) (l : L < x) (neg : x*g-2*f x < 0)
    (hs : upperSlope L x g f) :
    ∃ y, L ≤ y ∧ y < x ∧ f x/x^2 < f y/y^2 := by
  have px : 0 < x := p.trans l
  let e := (2*f x-x*g)/(2*x)
  have pe : 0 < e := div_pos (by linarith) (by positivity)
  obtain ⟨d,pd,slope⟩ := hs e pe
  let b := x^2*e/(|f x|+1)
  have pb : 0 < b := by unfold b;positivity
  let u := min d (min b (x-L)) / 2
  have pu : 0 < u := by unfold u; exact half_pos (lt_min pd (lt_min pb (sub_pos.mpr l)))
  have v : u < min d (min b (x-L)) := by unfold u at *;linarith
  rw [lt_min_iff,lt_min_iff] at v
  let y := x-u
  have ly : L ≤ y := by unfold y;linarith
  have py := p.trans_le ly
  have yx : y < x := by unfold y;linarith
  have st := (div_lt_iff₀ (sub_pos.mpr yx)).mp
    (slope y ly yx (by unfold y;linarith))
  have bd := (lt_div_iff₀ (by positivity : 0 < |f x|+1)).mp v.2.1
  have low : u*f x < x^2*e := by linarith [mul_le_mul_of_nonneg_left (le_abs_self (f x)) pu.le]
  have eq : x^2*g+2*x^2*e = 2*x*f x := by unfold e;field_simp;ring
  have upper : x^2*(g+e) < (x+y)*f x := by unfold y;linarith
  refine ⟨y,ly,yx,?_⟩
  rw [div_lt_div_iff₀ (by positivity) (by positivity)]
  linarith only [mul_lt_mul_of_pos_left st (sq_pos_of_pos px),
    mul_lt_mul_of_pos_right upper (sub_pos.mpr yx)]

theorem rim {L U : ℝ} (f g : ℝ → ℝ) (p : 0 < L) (ok : L ≤ U)
    (cont : ContinuousOn (fun x => f x / x^2) (Set.Icc L U))
    (cert : ∀ x, L < x → x ≤ U → x*g x-2*f x < 0 ∧ upperSlope L x (g x) f) :
    ∀ z ∈ Set.Icc L U, f z/z^2 ≤ f L/L^2 := by
  obtain ⟨x,hx,hmax⟩ := isCompact_Icc.exists_isMaxOn (Set.nonempty_Icc.mpr ok) cont
  rcases eq_or_lt_of_le hx.1 with e|e
  · subst x; exact fun _ hz => hmax hz
  obtain ⟨c,v⟩ := cert x e hx.2
  obtain ⟨y,ly,yx,l⟩ := better_left p e c v
  exact False.elim (not_lt_of_ge (hmax (show y ∈ Set.Icc L U from ⟨ly,yx.le.trans hx.2⟩)) l)

/-- A common threshold separates both closed report bands.
No single common failure point is assumed. -/
theorem decisive {X : Type} {a : X → ℝ} {Pass Fail : X → Prop}
    {e T : ℝ} (p : ∀ x, Pass x → a x ≤ T)
    (f : ∀ x, a x ≤ T+2*e → ¬Fail x)
    {x : X} (promise : Pass x ∨ Fail x) {y : ℝ} (obs : |y-a x| ≤ e) :
    Pass x ↔ y ≤ T+e := by
  rw [abs_le] at obs
  refine ⟨fun h => by linarith [p x h],fun h => ?_⟩
  exact promise.resolve_right (f x (by linarith))

end Rim18
end

#print axioms Rim18.cancel
#print axioms Rim18.better_left
#print axioms Rim18.rim
#print axioms Rim18.decisive
