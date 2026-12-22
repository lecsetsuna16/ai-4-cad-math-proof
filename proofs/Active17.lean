import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.FunProp
/-! Two different complete surfaces on the same adaptive path.
Coordinates are expressed in the orthonormal frame of the first row.
The second row's absolute components are U and V. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 1100000
namespace Active17

theorem overlap {x y e : ℝ} (d : |x-y| ≤ 2*e) :
    |(x+y)/2-x| ≤ e ∧ |(x+y)/2-y| ≤ e := by
  rw [abs_le] at d
  rw [abs_le,abs_le]
  exact ⟨⟨by linarith,by linarith⟩,by linarith,by linarith⟩

theorem slide_arc {x y d b U V t : ℝ} (x0 : 0 ≤ x) (y0 : 0 ≤ y)
    (d0 : 0 ≤ d) (u : 0 ≤ U) (v : 0 ≤ V) (v1 : V ≤ 1)
    (top : (x+d)^2+y^2 ≤ b^2)
    (endpt : b^2 ≤ (x+d)^2+(y+t)^2) (nn : 0 ≤ t) :
    ∃ r z : ℝ, 0 ≤ r ∧ r ≤ d ∧ 0 ≤ z ∧
      (x+r)^2+z^2=b^2 ∧ |U*r-V*(z-y)| ≤ t := by
  let Z := fun w : ℝ => Real.sqrt (b^2-(x+w)^2)
  let f := fun w : ℝ => U*w-V*(Z w-y)
  have sq (w : ℝ) (l : 0 ≤ w) (h : w ≤ d) : (x+w)^2+(Z w)^2=b^2 := by
    have c := pow_le_pow_left₀ (by linarith : 0 ≤ x+w)
      (by linarith : x+w ≤ x+d) 2
    dsimp [Z]
    rw [Real.sq_sqrt (by linarith [sq_nonneg y])]
    ring
  have pos (w : ℝ) : 0 ≤ Z w := Real.sqrt_nonneg _
  have low : f 0 ≤ 0 := by
    have a : y ≤ Z 0 := by nlinarith [sq 0 le_rfl d0,pos 0]
    dsimp [f]
    linarith [mul_nonneg v (sub_nonneg.mpr a)]
  have high : -t ≤ f d := by
    have m : Z d ≤ y+t := by nlinarith [sq d d0 le_rfl,pos d]
    have l := mul_le_mul_of_nonneg_left (show Z d-y ≤ t by linarith) v
    dsimp [f]
    linarith [mul_le_mul_of_nonneg_right v1 nn,mul_nonneg u d0]
  by_cases h : f d ≤ t
  · exact ⟨d,Z d,d0,le_rfl,pos _,sq d d0 le_rfl,abs_le.mpr ⟨high,h⟩⟩
  · have cont : Continuous f := by dsimp [f,Z];fun_prop
    obtain ⟨w,hw,he⟩ := intermediate_value_Icc d0 cont.continuousOn
      (show (0:ℝ) ∈ Set.Icc (f 0) (f d) from ⟨low,by linarith⟩)
    refine ⟨w,Z w,hw.1,hw.2,pos _,sq w hw.1 hw.2,?_⟩
    change |f w| ≤ t
    rw [he,abs_zero]
    exact nn

/-- One fixed first report works before U,V are chosen. -/
theorem common_first {a b c s e t : ℝ} (pa : 0 ≤ a) (ab : a ≤ b)
    (cs : c^2+s^2=1) (pc : 0 ≤ c) (ps : 0 ≤ s)
    (d1 : (b-a)*c ≤ 2*e) (d2 : (b-a)*s ≤ 2*t) :
    ∃ Y : ℝ, ∀ U V : ℝ, 0 ≤ U → 0 ≤ V → V ≤ 1 →
    ∃ x y : ℝ, x^2+y^2=b^2 ∧ |Y-a*c| ≤ e ∧ |Y-x| ≤ e ∧
      |U*(x-a*c)-V*(y-a*s)| ≤ 2*t := by
  refine ⟨(a*c+b*c)/2,?_⟩
  intro U V pu pv v1
  have dc := mul_nonneg (sub_nonneg.mpr ab) pc
  have ds := mul_nonneg (sub_nonneg.mpr ab) ps
  have bs : (a*c+(b-a)*c)^2+(b*s)^2=b^2 := by
    linarith only [show b^2*(c^2+s^2)=b^2 by rw [cs,mul_one]]
  have lo := pow_le_pow_left₀ (mul_nonneg pa ps) (by linarith : a*s ≤ b*s) 2
  have hi := pow_le_pow_left₀ (mul_nonneg (pa.trans ab) ps) (by linarith : b*s ≤ a*s+2*t) 2
  obtain ⟨r,z,r0,r1,_,eq,h⟩ := slide_arc (x:=a*c) (y:=a*s) (d:=(b-a)*c)
    (b:=b) (U:=U) (V:=V) (t:=2*t) (mul_nonneg pa pc) (mul_nonneg pa ps)
    dc pu pv v1 (by linarith) (by linarith) (by linarith)
  refine ⟨a*c+r,z,eq,abs_le.mpr ⟨by linarith,by linarith⟩,
    abs_le.mpr ⟨by linarith,by linarith⟩,?_⟩
  rw [add_sub_cancel_left]
  exact h

/-- Projecting onto the estimated direction loses at most the squared
perpendicular error. The inverse is not assumed to be a real design. -/
theorem projected {x y u v k e : ℝ} (dir : u^2+v^2=1)
    (err : (x-k*u)^2+(y-k*v)^2 ≤ e) :
    x^2+y^2-e ≤ (x*u+y*v)^2 := by
  have z : (x*u+y*v)^2+(x*v-y*u)^2=x^2+y^2 := by
    linarith only [show (x^2+y^2)*(u^2+v^2)=x^2+y^2 by rw [dir,mul_one]]
  have m : (x-k*u)^2+(y-k*v)^2 = (x*u+y*v-k)^2+(x*v-y*u)^2 := by
    linarith only [z,show k^2*(u^2+v^2)=k^2 by rw [dir,mul_one]]
  linarith [sq_nonneg (x*u+y*v-k)]

end Active17
end

#print axioms Active17.overlap
#print axioms Active17.slide_arc
#print axioms Active17.common_first
#print axioms Active17.projected
