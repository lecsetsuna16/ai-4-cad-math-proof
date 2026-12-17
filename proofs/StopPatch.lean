import SamplePatch
/-! The same two physical coordinates as round 8, all heights in micrometres.
The free coefficient z is visible at the centre, r is invisible there. -/
set_option autoImplicit false
noncomputable section
open SamplePatch
namespace StopPatch

def height (c p z r s t : ℝ) :=
  10000 + g s * (c-p+z*g t) + r*(2*s-1)*g t

def line (c p z r a b t : ℝ) :=
  bez t (10000+a*(c-p)) (10000+a*(c-p)+2*(a*z+b*r)) (10000+a*(c-p))

theorem bezier (c p z r s t : ℝ) :
    height c p z r s t = bez s (line c p z r 0 (-1) t)
      (line c p z r 2 0 t) (line c p z r 0 1 t) := by
  unfold height g line bez
  ring

theorem corner (c p z r s t : ℝ) (a : s = 0 ∨ s = 1) (b : t = 0 ∨ t = 1) :
    height c p z r s t = 10000 := by
  rcases a with rfl|rfl <;> rcases b with rfl|rfl <;> norm_num [height,g]

theorem stop (c p z r : ℝ) :
    10000 ≤ height c p z r (1/2) 0 ↔ p ≤ c := by
  norm_num [height,g]

theorem read (c p z r : ℝ) :
    height c p z r (1/2) (1/2) = 10000+c-p+z := by
  unfold height g
  ring

def feasible (theta u : ℝ) (follow : Bool) (w R c p z r : ℝ) : Prop :=
  c = theta ∧ p = u ∧ p = (if follow then u else 0) ∧
  10000 ≤ height c p z r (1/2) 0 ∧ |z| ≤ w ∧ |r| ≤ R

theorem projection (theta u : ℝ) (follow : Bool) (w R v : ℝ)
    (hu : 0 < u) (hr : 0 ≤ R) :
    (∃ c p z r, feasible theta u follow w R c p z r ∧
      height c p z r (1/2) (1/2) = v) ↔
      follow = true ∧ u ≤ theta ∧ |v-(10000+theta-u)| ≤ w := by
  constructor
  · rintro ⟨c,p,z,r,⟨rfl,rfl,b,k,bz,_⟩,rfl⟩
    rw [read,add_sub_cancel_left]
    refine ⟨?_,(stop c p z r).mp k,bz⟩
    cases follow
    · simp at b
      linarith
    · rfl
  · rintro ⟨rfl,k,bz⟩
    let z := v-(10000+theta-u)
    exact ⟨theta,u,z,0,⟨rfl,rfl,rfl,(stop _ _ _ _).mpr k,bz,by simpa using hr⟩,
      by rw [read];unfold z;ring⟩

theorem free_motion (c p z r r' : ℝ) :
    height c p z r (1/2) (1/2) = height c p z r' (1/2) (1/2) ∧
    height c p z r 1 (1/2) - height c p z r' 1 (1/2) = r-r' := by
  rw [read,read]
  exact ⟨rfl,by unfold height g;ring⟩

theorem previous_center (x y c d : ℝ) :
    SamplePatch.z x y c d (1/2) (1/2) = 10025+80*x+40*d := by
  unfold SamplePatch.z g
  ring

/-- Any pair of initial clearances separated by at most twice the height
error shares *all* point samples, even with a prescribed positive radius. -/
theorem indistinguishable (x y eta : ℝ) (h : |x-y| ≤ 2*eta) (s t : ℝ)
    (hs : 0 ≤ s ∧ s ≤ 1) :
    ∃ q, |height x 0 0 0 s t - q| ≤ eta ∧ |height y 0 0 0 s t - q| ≤ eta := by
  rw [common_readout]
  have k : height x 0 0 0 s t - height y 0 0 0 s t = g s*(x-y) := by
    unfold height
    ring
  obtain ⟨l,r⟩ := arch hs.1 hs.2
  rw [k,abs_mul,abs_of_nonneg l]
  exact (mul_le_of_le_one_left (abs_nonneg _) r).trans h

end StopPatch
end

#print axioms StopPatch.bezier
#print axioms StopPatch.corner
#print axioms StopPatch.stop
#print axioms StopPatch.read
#print axioms StopPatch.projection
#print axioms StopPatch.free_motion
#print axioms StopPatch.previous_center
#print axioms StopPatch.indistinguishable
