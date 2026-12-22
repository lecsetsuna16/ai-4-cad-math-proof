import Decision15
/-! Algebraic bridge for the elliptic through-bore. Distances squared
in the central slice. The 3D normal-extension argument is in the text. -/
set_option autoImplicit false
set_option maxHeartbeats 750000
noncomputable section
namespace Bore15
def f (g s h b v : ℝ) := (1+g*v^2)*b^2 - 2*s*h*v*b + h^2

theorem complete {g s w r v : ℝ} (eq : s^2 = 1+g) (hs : s ≠ 0) :
    f g s (g*r*w/s) r v =
       r^2 - g*r^2*w^2/s^2 + g*r^2*(v-w)^2 := by
  unfold f
  field_simp
  linear_combination -g*r^2*w^2*eq

theorem radial {g s h b r v R : ℝ}
    (hg : 0 ≤ g) (nr : 0 ≤ r) (big : r ≤ b) (hcap : s*h*v ≤ g*R) :
    2*(r-g*R)*(b-r) ≤ f g s h b v - f g s h r v := by
  unfold f
  have u : 0 ≤ g*v^2*(b+r)*(b-r) :=
    mul_nonneg (mul_nonneg (mul_nonneg hg (sq_nonneg _)) (by linarith)) (by linarith)
  linarith only [u,sq_nonneg (b-r),
    mul_nonneg (sub_nonneg.mpr hcap) (sub_nonneg.mpr big)]

theorem angular {g s h r v t R : ℝ}
    (bd : |g*r^2*(v+t)-2*s*h*r| ≤ 4*g*R^2) :
    -(4*g*R^2*|v-t|) ≤ f g s h r v - f g s h r t := by
  have z := mul_le_mul_of_nonneg_right bd (abs_nonneg (v-t))
  rw [← abs_mul] at z
  unfold f
  linarith only [(abs_le.mp z).1]

theorem tip {g s h b v r t R L : ℝ}
    (hg : 0 ≤ g) (nr : 0 ≤ r) (big : r ≤ b)
    (hcap : s*h*v ≤ g*R) (ang : |g*r^2*(v+t)-2*s*h*r| ≤ 4*g*R^2)
    (slope : 4*g*R^2 ≤ 2*(r-g*R)*L)
    (pos : 0 ≤ r-g*R) (cone : L*|v-t| ≤ b-r) :
    f g s h r t ≤ f g s h b v := by
  linarith only [radial hg nr big hcap,angular ang,
    mul_le_mul_of_nonneg_right slope (abs_nonneg (v-t)),
    mul_le_mul_of_nonneg_left cone pos]

theorem strict_hit {g s w r t R d η z : ℝ}
    (eq : s^2 = 1+g) (hs : s ≠ 0)
    (dn : d^2 = R^2 - g*r^2*w^2/s^2)
    (dz : z^2 = f g s (g*r*w/s) r t)
    (pos : 2*η < d) (nn : 0 ≤ z) (noise : 0 ≤ η) :
    2*η < d - min d z ↔
    g*r^2*(t-w)^2 < R^2-r^2-4*η*d+4*η^2 := by
  rw [complete eq hs] at dz
  have e : 2*η < d - min d z ↔ z < d - 2*η := by
    rw [lt_sub_comm, min_lt_iff]
    constructor
    · rintro (h|h) <;> linarith
    · exact Or.inr
  rw [e]
  constructor
  · intro lt
    linarith only [pow_lt_pow_left₀ lt nn (by decide : (2:ℕ) ≠ 0),dn,dz]
  · intro lt
    by_contra! h
    linarith only [lt,dn,dz,pow_le_pow_left₀ (by linarith : 0 ≤ d - 2*η) h 2]

end Bore15
end

#print axioms Bore15.complete
#print axioms Bore15.radial
#print axioms Bore15.angular
#print axioms Bore15.tip
#print axioms Bore15.strict_hit
