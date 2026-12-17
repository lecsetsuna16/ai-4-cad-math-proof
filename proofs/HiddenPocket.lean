import TiltProbe
/-! A shared rim shields an entire smaller square from every probe on
the allowed plane. The two solids are still far apart at a future query. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 800000
open GraphProbe CutShell TiltProbe
namespace HiddenPocket

abbrev g : ℝ := 3/4
abbrev m : ℝ := 2
abbrev h (x : ℝ) := base 10 g x
abbrev P (x y : ℝ) := probe 10 g m x y
abbrev S (U : Domain) (f : Field) (q : Point) := solid U (top 10 g f) q

variable {x y : ℝ} {U : Domain} {a b : Field} {q v : Point}

theorem deep (x y : ℝ) (low : q.z ≤ h q.x-1/25) :
    641/100 ≤ dist (P x y) q ^2 := by
  unfold P
  rw [expansion]
  unfold h at low
  unfold g m at *
  linarith [sq_nonneg (flat q.x q.y x y),sq_nonneg (q.z-base 10 (3/4) x)]

theorem rim {t : ℝ} (step : |t-y| ≤ 1/5) :
    dist (P x y) ⟨x,t,h x⟩ ^2 ≤ 629/100 := by
  have k := pow_le_pow_left₀ (abs_nonneg (t-y)) step 2
  rw [sq_abs] at k
  rw [dsq]
  dsimp [P,probe,h,TiltProbe.base,g,m]
  linarith

/-- The hypotheses only require a nearby common rim and a depth
threshold on points of the larger body absent from the smaller. -/
theorem invisible (nested : ∀ p, S U b p → S U a p)
    (below : ∀ p, S U a p → ¬ S U b p → p.z ≤ h p.x-1/25)
    (edge : ∃ t, |t-y| ≤ 1/5 ∧ S U b ⟨x,t,h x⟩)
    (ca : closest U (top 10 g a) (P x y) q)
    (cb : closest U (top 10 g b) (P x y) v) :
    dist (P x y) q = dist (P x y) v := by
  apply le_antisymm (ca.2 _ (nested _ cb.1))
  apply cb.2
  by_contra hn
  obtain ⟨t,small,both⟩ := edge
  have nn : 0 ≤ dist (P x y) q := Real.sqrt_nonneg _
  have sq := pow_le_pow_left₀ nn (ca.2 _ (nested _ both)) 2
  linarith [deep x y (below _ ca.1 hn),rim (x:=x) small]

def test (x y : ℝ) : Point := ⟨x,y,h x-1/25⟩

theorem witness (x y : ℝ)
    (low : |q.x-x| < 1/8 → |q.y-y| < 1/8 → q.z ≤ h q.x-1/4) :
    1/8 ≤ dist (test x y) q := by
  by_contra! near
  have sq : dist (test x y) q ^2 < (1/8:ℝ)^2 := by
    nlinarith only [near,show 0 ≤ dist (test x y) q from Real.sqrt_nonneg _]
  rw [dsq] at sq
  change (x-q.x)^2+(y-q.y)^2+(h x-1/25-q.z)^2 < _ at sq
  have lx : |q.x-x| < 1/8 := by
    have hx : (q.x-x)^2 < (1/8:ℝ)^2 := by
      linarith [sq_nonneg (y-q.y),sq_nonneg (h x-1/25-q.z)]
    rw [← sq_abs] at hx
    nlinarith only [hx,abs_nonneg (q.x-x)]
  have ly : |q.y-y| < 1/8 := by
    have hy : (q.y-y)^2 < (1/8:ℝ)^2 := by
      linarith [sq_nonneg (x-q.x),sq_nonneg (h x-1/25-q.z)]
    rw [← sq_abs] at hy
    nlinarith only [hy,abs_nonneg (q.y-y)]
  have b := low lx ly
  have t : 21/100 ≤ h x-1/25-q.z-3/4*(x-q.x) := by
    unfold h TiltProbe.base g at *
    linarith
  have z : (21/100:ℝ)^2 ≤ (h x-1/25-q.z-3/4*(x-q.x))^2 :=
    pow_le_pow_left₀ (by norm_num) t 2
  linarith [sq_nonneg (y-q.y),sq_nonneg ((x-q.x)+3/4*(h x-1/25-q.z))]

end HiddenPocket
end

#print axioms HiddenPocket.deep
#print axioms HiddenPocket.rim
#print axioms HiddenPocket.invisible
#print axioms HiddenPocket.witness
