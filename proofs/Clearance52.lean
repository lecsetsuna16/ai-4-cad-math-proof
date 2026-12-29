import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/- Exact scalar obligations. Geometric identities and analytic premises are separate. -/
namespace Clearance52

-- K = difference in radial heights, m = average second coordinate.
theorem radial (k m : ℝ) (h : 7/64 ≤ k) (g : m^2 - 9/64 ≤ k) :
    49/5120 * (1+m^2) ≤ k^2 := by
  nlinarith [sq_nonneg (k-7/64)]

theorem projected (x y m : ℝ) :
    (1+m^2)*(x^2+y^2) - (x-m*y)^2 = (m*x+y)^2 := by ring

theorem nonneighbor (x y z m : ℝ) (h : 7/64 ≤ x-m*y) (g : m^2 - 9/64 ≤ x-m*y) :
    49/5120 ≤ x^2+y^2+z^2 := by
  have hx := radial _ _ h g
  have hy := projected x y m
  have hp : 0 < 1+m^2 := by nlinarith [sq_nonneg m]
  have hh : 49/5120 ≤ x^2+y^2 := by
    apply le_of_mul_le_mul_left _ hp
    nlinarith [sq_nonneg (m*x+y)]
  linarith [sq_nonneg z]

theorem displacedPair (d da db d2 t : ℝ)
    (h : d ≤ d2 + da + db) (m : t+da+db < d) : t < d2 := by linarith

-- The following derivative minima are projections onto the same covector.
theorem edgeBand (u a b m r s t : ℝ)
    (hu : 0 ≤ u) (ha : 0 ≤ a) (hb : 0 ≤ b) (hp : 0 < m)
    (ht : m ≤ t) (hr : m ≤ r) (hs : m ≤ s)
    (h : u*t+a*r+b*s=0) : u=0 ∧ a=0 ∧ b=0 := by
  have hh : (u+a+b)*m ≤ 0 := by
    nlinarith [mul_le_mul_of_nonneg_left ht hu, mul_le_mul_of_nonneg_left hr ha,
      mul_le_mul_of_nonneg_left hs hb]
  have eq : u+a+b ≤ 0 := le_of_mul_le_mul_right (by simpa using hh) hp
  constructor
  · linarith
  constructor <;> linarith

theorem graphLift (dz dt dh ht s : ℝ) (h : dz=dt*s+ht*dh) :
    dz-ht*dh=dt*s := by linarith

theorem ambient (d out err lam : ℝ)
    (hd : 0 < d) (he : err ≤ lam*d) (hh : d/2 ≤ out+err) (hl : lam<1/2) :
    0<out := by
  have q := mul_lt_mul_of_pos_right hl hd
  linarith

theorem correctedRow (base rho eps row : ℝ) (hb : 0≤base) (hr : 0≤rho)
    (h : row ≤ base * eps) : rho * row ≤ (rho * base) * eps ∧ 0 ≤ rho * base := by
  exact ⟨by rw [mul_assoc]; exact mul_le_mul_of_nonneg_left h hr, mul_nonneg hr hb⟩

theorem zeroReport (a b y e : ℝ) (h : y-a ≤ e) (g : b-y ≤ e) : b-a ≤ 2*e := by linarith

theorem mirandaBox (r e k : ℝ) (hr : 0<r) (he : 0≤e) (h : e+k*r<r) :
    k<1 ∧ e < (1-k)*r := by
  constructor
  · apply lt_of_mul_lt_mul_right _ (le_of_lt hr)
    linarith
  · linarith

end Clearance52

#print axioms Clearance52.radial
#print axioms Clearance52.projected
#print axioms Clearance52.nonneighbor
#print axioms Clearance52.displacedPair
#print axioms Clearance52.edgeBand
#print axioms Clearance52.graphLift
#print axioms Clearance52.ambient
#print axioms Clearance52.correctedRow
#print axioms Clearance52.zeroReport
#print axioms Clearance52.mirandaBox
