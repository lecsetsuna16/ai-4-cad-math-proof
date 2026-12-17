import TiltProbe
/-! Certified direct reconstruction for the fixed tilted family.
The coordinatewise algebra uses nonnegative readings above the noise floor.
The geometric match uses a common right edge and slope at least 2/3. -/
set_option autoImplicit false
set_option maxHeartbeats 850000
noncomputable section
open GraphProbe CutShell
namespace HeightBox

def rect (W H : ℝ) : Domain := fun x y => 0 ≤ x ∧ x ≤ W ∧ 0 ≤ y ∧ y ≤ H
def rising (W H : ℝ) (f : Field) : Prop :=
  ∀ x y t, rect W H x y → x ≤ t → t ≤ W → f x y+2/3*(t-x) ≤ f t y

theorem matching {W H e : ℝ} {f g : Field} (ef : rising W H f) (eg : rising W H g)
    (edge : ∀ y, 0 ≤ y → y ≤ H → f W y = g W y)
    (baseOk : ∀ x y, rect W H x y → 0 ≤ g x y)
    (bound : ∀ x y, rect W H x y → f x y-g x y ≤ e) (pos : 0 ≤ e)
    (p : Point) (hp : solid (rect W H) f p) :
    ∃ r, solid (rect W H) g r ∧ dist p r ≤ 5/6*e := by
  obtain ⟨u,z,top⟩ := hp
  obtain ⟨x0,x1,y0,y1⟩ := u
  have ok : rect W H p.x p.y := ⟨x0,x1,y0,y1⟩
  by_cases h : p.x+e/2 ≤ W
  · let t := p.x+e/2
    have mark : rect W H t p.y := ⟨by unfold t;linarith,h,y0,y1⟩
    let v := min p.z (g t p.y)
    have ease : p.z - v ≤ 2/3*e := by
      have a := eg p.x p.y t ok (by unfold t;linarith) h
      have b := bound _ _ ok
      unfold v
      rcases le_total p.z (g t p.y) with l|l
      · rw [min_eq_left l];linarith
      · rw [min_eq_right l]
        unfold t at a ⊢
        linarith
    refine ⟨⟨t,p.y,v⟩,⟨mark,le_min z (baseOk _ _ mark),min_le_right _ _⟩,?_⟩
    have small : (p.z-v)^2 ≤ (2/3*e)^2 := pow_le_pow_left₀
      (sub_nonneg.mpr (min_le_left _ _)) ease 2
    unfold CutShell.dist
    rw [Real.sqrt_le_iff]
    refine ⟨by positivity,?_⟩
    change (p.x-t)^2+(p.y-p.y)^2+(p.z-v)^2 ≤ _
    rw [show p.x-t = -(e/2) by unfold t;ring,sub_self]
    linarith
  · have beyond := ef p.x p.y W ok x1 le_rfl
    rw [edge p.y y0 y1] at beyond
    refine ⟨⟨W,p.y,p.z⟩,⟨⟨x0.trans x1,le_rfl,y0,y1⟩,z,
      (by change p.z ≤ g W p.y;linarith)⟩,?_⟩
    unfold CutShell.dist
    dsimp
    rw [sub_self,sub_self,zero_pow (by decide : 2 ≠ 0),add_zero,add_zero,
        Real.sqrt_sq_eq_abs,abs_of_nonpos (sub_nonpos.mpr x1)]
    linarith

theorem interval {m w eta B L A v d : ℝ} (mp : 0 < m)
    (floor : eta ≤ w) (noise : |d-w| ≤ eta)
    (low : B-(m*L)^2-2*m*v ≤ d^2)
    (high : d^2 ≤ B+A^2-2*m*v) :
    let l := (B-(m*L)^2-(w+eta)^2)/(2*m)
    let u := (B+A^2-(w-eta)^2)/(2*m)
    l ≤ v ∧ v ≤ u ∧ |v-(l+u)/2| ≤ ((m*L)^2+A^2+4*w*eta)/(4*m) := by
  have p2 : 0 < 2*m := by linarith
  obtain ⟨l,r⟩ := abs_le.mp noise
  have dl : (w-eta)^2 ≤ d^2 := pow_le_pow_left₀ (by linarith) (by linarith) 2
  have du : d^2 ≤ (w+eta)^2 := pow_le_pow_left₀ (by linarith) (by linarith) 2
  dsimp
  have a : (B-(m*L)^2-(w+eta)^2)/(2*m) ≤ v :=
    (div_le_iff₀ p2).mpr (by linarith)
  have b : v ≤ (B+A^2-(w-eta)^2)/(2*m) :=
    (le_div_iff₀ p2).mpr (by linarith)
  refine ⟨a,b,?_⟩
  rw [show ((m*L)^2+A^2+4*w*eta)/(4*m) =
      ((B+A^2-(w-eta)^2)/(2*m) - (B-(m*L)^2-(w+eta)^2)/(2*m))/2 by
        field_simp;ring]
  exact abs_le.mpr ⟨by linarith,by linarith⟩

end HeightBox
end

#print axioms HeightBox.matching
#print axioms HeightBox.interval
