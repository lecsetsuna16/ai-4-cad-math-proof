import Joint32

namespace Threshold32
open Even31
set_option autoImplicit false

/-- A two-query counterstrategy commits to the first reply before learning q2.
    The witness pair then replays both replies. Queries can be padded by repeats. -/
theorem two_lower {Q X Y : Type} (R : X → Q → Y → Prop)
    (pass bad : X → Prop)
    (attack : ∀ a, ∃ r, ∀ b, ∃ u x y,
       pass x ∧ bad y ∧ R x a r ∧ R y a r ∧ R x b u ∧ R y b u)
    (a : Q) (second : Y → Q) (decision : Y → Y → Bool)
    (ok : ∀ r u x, pass x → R x a r → R x (second r) u → decision r u = true)
    (no : ∀ r u y, bad y → R y a r → R y (second r) u → decision r u = false) :
    False := by
  obtain ⟨r,can⟩ := attack a
  obtain ⟨u,x,y,px,byy,f,g,h,k⟩ := can (second r)
  exact Bool.noConfusion ((ok r u x px f h).symm.trans (no r u y byy g k))

/-- For response constants a,b and opposite slopes h,j, derive a necessary
    readout radius for the even pair (4,2), allowing either equality. -/
theorem radius {a b h j t e x y : ℝ} (l : h < 0) (r : 0 < j)
    (u : x ≤ a+h*t+e) (v : y ≤ b+j*t+e)
    (p : rnd x = 4) (q : rnd y = 2) :
    j*(7/2-a)-h*(3/2-b) ≤ (j-h)*e := by
  have A := (edges ((spec _ _).mp p)).1
  have B := (edges ((spec _ _).mp q)).1
  norm_num at A B
  have h₁ : 7/2-a ≤ h*t+e := by linarith
  have h₂ : 3/2-b ≤ j*t+e := by linarith
  nlinarith only [mul_le_mul_of_nonneg_left h₁ r.le,
    mul_le_mul_of_nonpos_left h₂ l.le]

theorem closed_hit : rnd (7/2) = 4 ∧ rnd (3/2) = 2 := by
  constructor <;> apply eval_cell <;> norm_num [Cell]

/-- The two scalar probes have to use one t. -/
theorem micro {s t e f : ℝ} (u : |e| ≤ 1/20) (v : |f| ≤ 1/20) :
    let x := rnd (2+s+t+e)
    let y := rnd (2+s-t+f)
    (s ≤ -3/5 → x+y < 4) ∧ (3/5 ≤ s → 4 < x+y) := by
  have h := edges (in_cell (2+s+t+e))
  have k := edges (in_cell (2+s-t+f))
  dsimp
  constructor
  · intro a
    exact_mod_cast (show (rnd (2+s+t+e) : ℝ) + (rnd (2+s-t+f) : ℝ) < 4 from
      by linarith [(abs_le.mp u).2,(abs_le.mp v).2])
  · intro a
    exact_mod_cast (show (4:ℝ) < (rnd (2+s+t+e) : ℝ) + (rnd (2+s-t+f) : ℝ) from
      by linarith [(abs_le.mp u).1,(abs_le.mp v).1])
end Threshold32
#print axioms Threshold32.two_lower
#print axioms Threshold32.radius
#print axioms Threshold32.closed_hit
#print axioms Threshold32.micro
