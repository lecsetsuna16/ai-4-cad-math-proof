import TiltProbe
/-! Composition with a nominal norming inequality. No noise distribution. -/
set_option autoImplicit false
set_option maxHeartbeats 600000
noncomputable section
open GraphProbe CutShell
namespace SectionBound

variable {U : Domain} {f g : Field} {K G M R : ℝ} {p a b : Point}
variable {e x y : ℝ}

theorem nominal (cv : convexBase U) (kp : 0 < K)
    (lf : slope U f K) (lg : slope U g K) (up : U p.x p.y)
    (z : 0 ≤ p.z) (af : f p.x p.y ≤ p.z) (ag : g p.x p.y ≤ p.z)
    (ca : closest U f p a) (cb : closest U g p b)
    (en : 0 ≤ e) (close : |dist p a-dist p b| ≤ e)
    (fa : flat a.x a.y x y ≤ R) (fb : flat b.x b.y x y ≤ R)
    (nonnegative : 0 ≤ G*M)
    (modulus : ∀ i j, U i j → |(f x y - g x y) - (f i j - g i j)| ≤ G*M*flat i j x y) :
    |f x y - g x y| ≤ K*e + G*M*R := by
  obtain ⟨l,h⟩ := abs_le.mp close
  have t := gain cv lf kp ⟨up,z,af⟩ ca cb en (by linarith)
  have u := gain cv lg kp ⟨up,z,ag⟩ cb ca en h
  have ra := abs_le.mp (le_trans (modulus _ _ ca.1.1)
    (mul_le_mul_of_nonneg_left fa nonnegative))
  have rb := abs_le.mp (le_trans (modulus _ _ cb.1.1)
    (mul_le_mul_of_nonneg_left fb nonnegative))
  exact abs_le.mpr ⟨by linarith,by linarith⟩

/-- The fields differ at most M everywhere. At one of the nominal
sample coordinates the difference is at least gamma times M. -/
theorem task {gamma : ℝ} (cv : convexBase U) (kp : 0 < K)
    (lf : slope U f K) (lg : slope U g K) (up : U p.x p.y)
    (z : 0 ≤ p.z) (af : f p.x p.y ≤ p.z) (ag : g p.x p.y ≤ p.z)
    (ca : closest U f p a) (cb : closest U g p b)
    (en : 0 ≤ e) (close : |dist p a-dist p b| ≤ e)
    (fa : flat a.x a.y x y ≤ R) (fb : flat b.x b.y x y ≤ R)
    (nonnegative : 0 ≤ G*M)
    (modulus : ∀ i j, U i j → |(f x y - g x y) - (f i j - g i j)| ≤ G*M*flat i j x y)
    (norming : gamma*M ≤ |f x y-g x y|)
    (margin : G*R < gamma)
    (all : ∀ i j, U i j → |f i j-g i j| ≤ M)
    (nf : ∀ i j, U i j → 0 ≤ f i j) (ng : ∀ i j, U i j → 0 ≤ g i j)
    {w s t : Point} (sa : closest U f w s) (sb : closest U g w t) :
    |dist w s - dist w t| ≤ K*e/(gamma-G*R) := by
  have osc := nominal cv kp lf lg up z af ag ca cb en close fa fb nonnegative modulus
  have limit : M ≤ K*e/(gamma-G*R) := by
    apply (le_div_iff₀ (sub_pos.mpr margin)).mpr
    linarith only [norming,osc]
  have a1 := abs_le.mp (all _ _ sa.1.1)
  have b1 := abs_le.mp (all _ _ sb.1.1)
  have mp : 0 ≤ M := (abs_nonneg _).trans (all _ _ sa.1.1)
  have l := upper ng sa sb mp a1.2
  have r := upper nf sb sa mp (by linarith)
  exact abs_le.mpr ⟨by linarith,by linarith⟩

end SectionBound
end

#print axioms SectionBound.nominal
#print axioms SectionBound.task
