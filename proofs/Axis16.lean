import Recovery
/-! Scalar certificates for the new axis reduction. Lengths in mm.
Geometric existence of the contact bracketing and projection are separate. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 900000
namespace Axis16

def f (h b v : ℝ) := (1 + 9/16*v^2)*b^2 - 2*(5/4)*h*b*v + h^2

/-- The excess distance squared above the tip pays for moving the probe. -/
theorem slack {h b v t : ℝ} (hx : 0 ≤ h) (hu : h ≤ 2259/500)
    (vv : 0 ≤ v) (vo : v ≤ 17/20) (tt : 0 ≤ t) (to' : t ≤ 17/20)
    (cone : 40*|v-t| ≤ b-249/25) :
    7*(b-249/25) ≤ f h b v - f h (249/25) t := by
  have db : 0 ≤ b-249/25 := by linarith [abs_nonneg (v-t)]
  have hv : h*v ≤ 2259/500*(17/20) :=
    mul_le_mul hu vo vv (by norm_num)
  have radial : (103/10)*(b-249/25) ≤ f h b v - f h (249/25) v := by
    have z := mul_nonneg (sq_nonneg v) (mul_nonneg (show 0 ≤ b+249/25 by linarith) db)
    have m := mul_nonneg (sub_nonneg.mpr hv) db
    unfold f
    linarith only [db,z,m,sq_nonneg (b-249/25)]
  let c := (9/16)*(249/25)^2*(v+t)-2*(5/4)*h*(249/25)
  have cb : |c| ≤ 113 := by
    dsimp [c]
    rw [abs_le]
    constructor <;> linarith
  have ab := mul_le_mul_of_nonneg_right cb (abs_nonneg (v-t))
  rw [← abs_mul] at ab
  have low := (abs_le.mp ab).1
  dsimp [c] at low
  unfold f at *
  linarith only [low,db,radial,cone]

/-- Even two different reference contacts cannot strictly straddle an
available radius-B point with the same lower quadratic envelope. -/
theorem no_straddle {a b x k H : ℝ}
    (left : a < x) (right : x < b)
    (lo : a^2 - 2*k*a ≤ H) (hi : b^2 - 2*k*b ≤ H)
    (mid : H ≤ x^2 - 2*k*x) : False := by
  rcases le_total k x with h|h
  · linarith [mul_pos (sub_pos.mpr right) (show 0 < b+x-2*k by linarith)]
  · linarith [mul_pos (sub_pos.mpr left) (show 0 < 2*k-a-x by linarith)]

/-- Relative to a true added point at b, lifting from b to B
gains at least one quarter of the radial difference per unit travel. -/
theorem projection {A C v w b u : ℝ} (nn : 0 ≤ A) (cc : 0 ≤ C)
    (norm : u ≤ A+C) (v0 : 1/4 ≤ v) (w0 : 1/4 ≤ w) (bd : b ≤ 251/25) :
    u*(251/25-b)/4 ≤ (5/4*A*v+C*w)*(251/25-b) := by
  have est : u/4 ≤ 5/4*A*v+C*w := by
    linarith [mul_le_mul_of_nonneg_left v0 nn,mul_le_mul_of_nonneg_left w0 cc]
  linarith only [mul_le_mul_of_nonneg_right est (sub_nonneg.mpr bd)]

/-- A strict hit at a free query forces a strict hit at the common
axis query. d,a are query distances to reference and new material.
D,T are the reference and tip distances at that axis query. -/
theorem transfer {D T d a u b m : ℝ} (nn : 0 ≤ D)
    (na : 0 ≤ a) (travel : u ≤ 13) (bb : 249/25 ≤ b)
    (triangle : T ≤ a+u)
    (sl : T^2 + 7*(b-249/25) ≤ m)
    (move : d^2-a^2 ≤ D^2-m-u*(251/25-b)/2)
    (hit : a+1/50 < d) : T+1/50 < D := by
  have sq := pow_lt_pow_left₀ hit (by linarith) (by decide : (2:ℕ) ≠ 0)
  have budget : u/25 ≤ 7*(b-249/25) + u*(251/25-b)/2 := by
    linarith [mul_nonneg (sub_nonneg.mpr travel) (sub_nonneg.mpr bb)]
  by_contra! h
  linarith only [sq,triangle,budget,move,sl,pow_le_pow_left₀ nn h 2]

end Axis16
end

#print axioms Axis16.slack
#print axioms Axis16.no_straddle
#print axioms Axis16.projection
#print axioms Axis16.transfer
