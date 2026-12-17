import GraphProbe
/-! Bounds for a distance probe on a nominal plane normal. -/
set_option autoImplicit false
set_option maxHeartbeats 900000
noncomputable section
open GraphProbe CutShell
namespace TiltProbe

def base (H g x : ℝ) := H+g*x
def top (H g : ℝ) (r : Field) (x y : ℝ) := base H g x+r x y
def probe (H g m x y : ℝ) : Point := ⟨x-m*g,y,base H g x+m⟩

variable {U : Domain} {H g m x y L : ℝ} {r : Field} {q : Point}

theorem expansion (H g m x y : ℝ) (q : Point) :
    dist (probe H g m x y) q ^2 = m^2*(1+g^2) + flat q.x q.y x y ^2 +
      (q.z-base H g x)^2-2*m*(q.z-base H g q.x) := by
  rw [dsq,fsq];dsimp [probe,base];ring

theorem comparison (m0 : 0 ≤ m) (mem : U x y) (lip : lipschitz U r L)
    (cq : closest U (top H g r) (probe H g m x y) q) :
    m^2*(1+g^2)+(flat q.x q.y x y)^2-2*m*(r x y+L*flat q.x q.y x y)
      ≤ dist (probe H g m x y) q ^2 := by
  have v := lip q.x q.y x y cq.1.1 mem
  have thick := cq.1.2.2
  unfold top at thick
  have le : q.z-base H g q.x ≤ r x y+L*flat q.x q.y x y := by linarith
  rw [expansion]
  linarith [sq_nonneg (q.z-base H g x),mul_le_mul_of_nonneg_left le m0]

theorem reference (mem : U x y) (solidTop : 0 ≤ top H g r x y)
    (cq : closest U (top H g r) (probe H g m x y) q) :
    dist (probe H g m x y) q ^2 ≤ m^2*(1+g^2)+(r x y)^2-2*m*r x y := by
  let w : Point := ⟨x,y,top H g r x y⟩
  have u := cq.2 w ⟨mem,solidTop,le_rfl⟩
  apply (pow_le_pow_left₀ (show 0 ≤ dist (probe H g m x y) q from Real.sqrt_nonneg _) u 2).trans
  rw [dsq]
  dsimp [w,top,probe,base];apply le_of_eq;ring

/-- Any minimizing point lies in the stated world-space disk. -/
theorem footprint (m0 : 0 ≤ m) (mem : U x y) (lip : lipschitz U r L)
    (solidTop : 0 ≤ top H g r x y)
    (cq : closest U (top H g r) (probe H g m x y) q)
    {A R : ℝ} (bound : |r x y| ≤ A) (rad : m*L ≤ R)
    (radius : A^2 + (m*L)^2 ≤ (R-m*L)^2) :
    flat q.x q.y x y ≤ R := by
  have c := comparison m0 mem lip cq
  have u := reference mem solidTop cq
  have sq : (r x y)^2 ≤ A^2 := by
    rw [← sq_abs]
    exact pow_le_pow_left₀ (abs_nonneg _) bound _
  have v : (flat q.x q.y x y-m*L)^2 ≤ (R-m*L)^2 := by
    linarith only [c,u,sq,radius]
  by_contra! high
  nlinarith only [v,high,rad]

/-- At a nominal zero of a perturbation the change of distance is
quadratic in the perturbation slope (even when the plane is tilted). -/
theorem null_band (m0 : 0 ≤ m) (mem : U x y) (lip : lipschitz U r L)
    (solidTop : 0 ≤ top H g r x y)
    (cq : closest U (top H g r) (probe H g m x y) q)
    (zero : r x y = 0)
    {d e : ℝ} (d0 : 0 ≤ d) (nom : d^2 = m^2*(1+g^2))
    (slack : (d-e)^2 ≤ d^2-(m*L)^2) :
    d-e ≤ dist (probe H g m x y) q ∧ dist (probe H g m x y) q ≤ d := by
  have c := comparison m0 mem lip cq
  have u := reference mem solidTop cq
  rw [zero] at c u
  have nn : 0 ≤ dist (probe H g m x y) q := Real.sqrt_nonneg _
  have lower : (d-e)^2 ≤ dist (probe H g m x y) q ^2 := by
    linarith only [slack,nom,c,sq_nonneg (flat q.x q.y x y-m*L)]
  have upper : dist (probe H g m x y) q ^2 ≤ d^2 := by linarith only [nom,u]
  constructor
  · nlinarith only [lower,nn]
  · nlinarith only [upper,d0]

end TiltProbe
end

#print axioms TiltProbe.expansion
#print axioms TiltProbe.comparison
#print axioms TiltProbe.reference
#print axioms TiltProbe.footprint
#print axioms TiltProbe.null_band
