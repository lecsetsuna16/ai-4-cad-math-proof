import CutShell
/-! Distance probes on subgraphs. All coordinates are in the world frame.
Existence of closest points, and the derivation of spline slope bounds,
are separate inputs to the geometric transfer theorem. -/
set_option autoImplicit false
set_option maxHeartbeats 900000
noncomputable section
open CutShell
namespace GraphProbe
abbrev Field := ℝ → ℝ → ℝ
abbrev Domain := ℝ → ℝ → Prop

def solid (U : Domain) (f : Field) (q : Point) : Prop :=
  U q.x q.y ∧ 0 ≤ q.z ∧ q.z ≤ f q.x q.y

def closest (U : Domain) (f : Field) (p q : Point) : Prop :=
  solid U f q ∧ ∀ w, solid U f w → dist p q ≤ dist p w

def ray (q p : Point) (t : ℝ) : Point :=
  ⟨q.x+t*(p.x-q.x),q.y+t*(p.y-q.y),q.z+t*(p.z-q.z)⟩

def convexBase (U : Domain) : Prop :=
  ∀ p q : Point, U p.x p.y → U q.x q.y → ∀ t : ℝ, 0 ≤ t → t ≤ 1 →
    U (ray p q t).x (ray p q t).y

def residual (f : Field) (q : Point) := q.z - f q.x q.y

def slope (U : Domain) (f : Field) (K : ℝ) : Prop :=
  ∀ p q : Point, U p.x p.y → U q.x q.y →
    residual f p - residual f q ≤ K*dist p q

def flat (x y a b : ℝ) := Real.sqrt ((x-a)^2+(y-b)^2)

def lipschitz (U : Domain) (f : Field) (L : ℝ) : Prop :=
  ∀ x y a b, U x y → U a b → f x y-f a b ≤ L*flat x y a b

theorem dsq (p q : Point) :
    dist p q ^2 = (p.x-q.x)^2+(p.y-q.y)^2+(p.z-q.z)^2 :=
  Real.sq_sqrt (by positivity)

theorem fsq (x y a b : ℝ) : flat x y a b ^2 = (x-a)^2+(y-b)^2 :=
  Real.sq_sqrt (by positivity)

theorem slope_of_lipschitz {U : Domain} {f : Field} {L K : ℝ} (lip : lipschitz U f L)
    (kp : 0 ≤ K) (bound : 1+L^2 ≤ K^2) : slope U f K := by
  intro p q hp hq
  let u := flat q.x q.y p.x p.y
  have eq : dist p q ^2 = (p.z-q.z)^2+u^2 := by
    dsimp [u];rw [dsq,fsq]; ring
  have nn : 0 ≤ dist p q := Real.sqrt_nonneg _
  have sq : (p.z-q.z+L*u)^2 ≤ (K*dist p q)^2 := by
    rw [mul_pow,eq]
    have k := mul_le_mul_of_nonneg_right bound
       (show 0 ≤ (p.z-q.z)^2+u^2 by positivity)
    nlinarith only [k,sq_nonneg (L*(p.z-q.z)-u)]
  have le : p.z-q.z+L*u ≤ K*dist p q := by
    nlinarith only [sq,mul_nonneg kp nn]
  unfold residual
  dsimp [u] at le
  linarith [lip q.x q.y p.x p.y hq hp]

theorem ray_distance (p q : Point) (t : ℝ) (lo : 0 ≤ t) (hi : t ≤ 1) :
    dist (ray q p t) q = t*dist p q ∧ dist p (ray q p t) = (1-t)*dist p q := by
  have eq : dist (ray q p t) q ^2 = (t*dist p q)^2 := by
    rw [dsq,mul_pow,dsq];dsimp [ray];ring
  have eq' : dist p (ray q p t) ^2 = ((1-t)*dist p q)^2 := by
    rw [dsq,mul_pow,dsq];dsimp [ray];ring
  have n (a b : Point) : 0 ≤ dist a b := Real.sqrt_nonneg _
  constructor
  · nlinarith only [eq,n (ray q p t) q,mul_nonneg lo (n p q)]
  · nlinarith only [eq',n p (ray q p t),mul_nonneg (sub_nonneg.mpr hi) (n p q)]

variable {U : Domain} {f g : Field} {K : ℝ} {p a b : Point}

/-- Pointwise one-sided transfer, at the *other* body's closest point.
There is no unique-projection or differentiability hypothesis. -/
theorem gain (cv : convexBase U) (lip : slope U f K) (kp : 0 < K)
    (over : U p.x p.y ∧ 0 ≤ p.z ∧ f p.x p.y ≤ p.z)
    (ca : closest U f p a) (cb : closest U g p b)
    {e : ℝ} (en : 0 ≤ e) (close : dist p b-dist p a ≤ e) :
    f b.x b.y - g b.x b.y ≤ K*e := by
  by_contra! bad
  let D := dist p b
  let d := f b.x b.y - g b.x b.y
  have hit : d ≤ K*D := by
    have l := lip p b over.1 cb.1.1
    unfold residual at l
    dsimp [d,D]
    linarith [over.2.2,cb.1.2.2]
  have dp : 0 < d := lt_of_le_of_lt (mul_nonneg kp.le en) bad
  have pos := lt_of_lt_of_le dp hit
  let t := d/(K*D)
  have t0 : 0 ≤ t := (div_pos dp pos).le
  have t1 : t ≤ 1 := (div_le_iff₀ pos).mpr (by linarith)
  have step : K*(t*D) = d := by
    rw [show K*(t*D) = t*(K*D) by ring]
    exact div_mul_cancel₀ _ pos.ne'
  have arc := ray_distance p b t t0 t1
  have xy := cv b p cb.1.1 over.1 t t0 t1
  have mat : solid U f (ray b p t) := by
    refine ⟨xy,?_,?_⟩
    · dsimp [ray]
      nlinarith [mul_nonneg t0 over.2.1,mul_nonneg (sub_nonneg.mpr t1) cb.1.2.1]
    · have k := lip (ray b p t) b xy cb.1.1
      rw [arc.1] at k
      unfold residual at k
      change K*(t*dist p b) = f b.x b.y-g b.x b.y at step
      linarith [cb.1.2.2]
  have z := ca.2 _ mat
  rw [arc.2] at z
  have small : t*D ≤ e := by dsimp [D];linarith
  apply (not_le_of_gt bad)
  change d ≤ K*e
  rw [← step]
  exact mul_le_mul_of_nonneg_left small kp.le

/-- Move vertically at a fixed base coordinate. -/
theorem upper (nonneg : ∀ x y, U x y → 0 ≤ g x y) (ca : closest U f p a) (cb : closest U g p b)
    {e : ℝ} (en : 0 ≤ e) (small : f a.x a.y-g a.x a.y ≤ e) :
    dist p b-dist p a ≤ e := by
  by_cases h : a.z ≤ g a.x a.y
  · linarith [cb.2 a ⟨ca.1.1,ca.1.2.1,h⟩]
  have positive : 0 ≤ g a.x a.y := nonneg _ _ ca.1.1
  let w : Point := ⟨a.x,a.y,g a.x a.y⟩
  have mat : solid U g w := ⟨ca.1.1,positive,le_rfl⟩
  have move := slide p a w rfl rfl
  have v : |a.z-w.z| ≤ e := by
    change |a.z-g a.x a.y| ≤ e
    rw [abs_of_nonneg (by linarith : 0 ≤ a.z-g a.x a.y)]
    linarith [ca.1.2.2]
  linarith [cb.2 w mat]

theorem gap_lower (lip : slope U g K) (s : Point) (inside : U s.x s.y)
    (cb : closest U g s b) : s.z - g s.x s.y ≤ K*dist s b := by
  have k := lip s b inside cb.1.1
  unfold residual at k
  linarith [cb.1.2.2]

end GraphProbe
end

#print axioms GraphProbe.dsq
#print axioms GraphProbe.fsq
#print axioms GraphProbe.slope_of_lipschitz
#print axioms GraphProbe.ray_distance
#print axioms GraphProbe.gain
#print axioms GraphProbe.upper
#print axioms GraphProbe.gap_lower
