import FiveGlobal
/-! A pair in the bent AC record with identical vertices and a common
pre-edit distance oracle. Both surfaces are fixed before any query. -/
set_option autoImplicit false
set_option maxHeartbeats 1100000
noncomputable section
open FiveTerrain CutShell
namespace Bent15

def peak (x y : ℝ) := max 0 (min (2*(x-y)) (min (6/5*(y+1)) (3/2*(1-x))))
def bow (x y : ℝ) := 1-67/72*peak x y-(x^2+y^2)/2
def height (s u x y : ℝ) := 10 + peak x y - u*(x-y)+s*bow x y
def shape (s u : ℝ) : Body := fun p => baseBox p ∧ p.z ≤ height s u p.x p.y
abbrev a : ℝ := 1/100
abbrev tau : ℝ := 7/50

theorem nodal (s : ℝ) :
    height s 0 (-1) (-1) = 10 ∧ height s 0 1 (-1) = 10 ∧
    height s 0 1 1 = 10 ∧ height s 0 (-1) 1 = 10 ∧
    height s 0 (1/3) (-(1/6)) = 11 := by
  norm_num [height,bow,peak]

theorem range {x y : ℝ} (xl : -1 ≤ x) (xu : x ≤ 1)
    (yl : -1 ≤ y) (yu : y ≤ 1) : 0 ≤ bow x y ∧ bow x y ≤ 1 := by
  let m := peak x y
  have lo : 0 ≤ m := le_max_left _ _
  have up : m ≤ 1 ∧ |x| ≤ 1-2*m/3 ∧ |y| ≤ 1-5*m/6 := by
    by_cases h : m ≤ 0
    · rw [abs_le,abs_le];exact ⟨by linarith,⟨by linarith,by linarith⟩,⟨by linarith,by linarith⟩⟩
    · have w : m ≤ min (2*(x-y)) (min (6/5*(y+1)) (3/2*(1-x))) := by
        dsimp [m,peak] at h ⊢
        rw [max_le_iff] at h
        exact max_le (le_of_not_ge (fun v => h ⟨le_rfl,v⟩)) le_rfl
      rw [le_min_iff,le_min_iff] at w
      rw [abs_le,abs_le]
      exact ⟨by linarith,⟨by linarith,by linarith⟩,⟨by linarith,by linarith⟩⟩
  have bx := pow_le_pow_left₀ (abs_nonneg _) up.2.1 2
  have by' := pow_le_pow_left₀ (abs_nonneg _) up.2.2 2
  rw [sq_abs] at bx by'
  change 0 ≤ 1-67/72*m-(x^2+y^2)/2 ∧ 1-67/72*m-(x^2+y^2)/2 ≤ 1
  constructor
  · nlinarith [mul_nonneg lo (sub_nonneg.mpr up.1)]
  · linarith [sq_nonneg x,sq_nonneg y]

theorem pre_delta {s : ℝ} (small : |s| ≤ a) (p : Point) (box : baseBox p) :
    0 ≤ height s 0 p.x p.y ∧
    |height s 0 p.x p.y-height 0 0 p.x p.y| ≤ a := by
  obtain ⟨xl,xu,yl,yu,_⟩ := box
  obtain ⟨bl,bu⟩ := range xl xu yl yu
  have bound : |s*bow p.x p.y| ≤ a := by
    rw [abs_mul,abs_of_nonneg bl]
    exact (mul_le_mul_of_nonneg_left bu (abs_nonneg s)).trans (by simpa using small)
  have nn : 0 ≤ peak p.x p.y := le_max_left _ _
  unfold height
  have b := abs_le.mp bound
  unfold a at *
  rw [abs_le]
  exact ⟨by linarith,by linarith,by linarith⟩

theorem vertical {s t : ℝ} (start : ∀ p, baseBox p → 0 ≤ height s 0 p.x p.y) (nn : ∀ p, baseBox p → 0 ≤ height t 0 p.x p.y)
    (le : ∀ p, baseBox p → height s 0 p.x p.y-height t 0 p.x p.y ≤ a)
    (q : Point) : D (shape t 0) q - a ≤ D (shape s 0) q := by
  let o : Point := ⟨0,0,0⟩
  have m : baseBox o := by norm_num [baseBox,o]
  apply far ⟨o,m,start o m⟩
  intro p hp
  let w : Point := ⟨p.x,p.y,min p.z (height t 0 p.x p.y)⟩
  have z := hp.1
  have mat : shape t 0 w :=
    ⟨⟨z.1,z.2.1,z.2.2.1,z.2.2.2.1,le_min z.2.2.2.2 (nn p z)⟩,min_le_right _ _⟩
  have dif : |p.z-w.z| ≤ a := by
    dsimp [w]
    rcases le_total p.z (height t 0 p.x p.y) with l|l
    · rw [min_eq_left l];norm_num [a]
    · rw [min_eq_right l,abs_of_nonneg (sub_nonneg.mpr l)]
      linarith [hp.2,le p z]
  linarith [atBody (q:=q) mat,slide q p w rfl rfl]

theorem common (s : ℝ) (small : |s| ≤ a) (q : Point) :
    |D (shape s 0) q-D (shape 0 0) q| ≤ a := by
  have h (p : Point) (b : baseBox p) := pre_delta small p b
  have z (p : Point) (b : baseBox p) := pre_delta (s:=0) (by norm_num [a]) p b
  have l := vertical (s:=s) (t:=0) (fun p b => (h p b).1) (fun p b => (z p b).1)
    (fun p b => (abs_le.mp (h p b).2).2) q
  have u := vertical (s:=0) (t:=s) (fun p b => (z p b).1) (fun p b => (h p b).1)
    (fun p b => by linarith [(abs_le.mp (h p b).2).1]) q
  exact abs_le.mpr ⟨by linarith,by linarith⟩

theorem fail_high : D (shape a 1) Q < tau := by
  let p : Point := ⟨2/25,-2/25,5083/500⟩
  have inside : shape a 1 p := by norm_num [shape,baseBox,p,height,peak,bow,a]
  apply lt_of_le_of_lt (atBody inside)
  unfold CutShell.dist
  apply (Real.sqrt_lt (by positivity) (by norm_num [tau])).mpr
  norm_num [p,Q,tau]

theorem pass_low : tau ≤ D (shape (-a) 1) Q := by
  apply far ⟨⟨0,0,0⟩,by norm_num [shape,baseBox,height,peak,bow,a]⟩
  intro p hp
  by_contra! small
  have sq := distSq Q p
  have nn : 0 ≤ CutShell.dist Q p := Real.sqrt_nonneg _
  unfold tau at small
  have dist2 : p.x^2+p.y^2+(10+6/25-p.z)^2 < (7/50:ℝ)^2 := by
    have lt2 := pow_lt_pow_left₀ small nn (by decide : (2:ℕ) ≠ 0)
    rw [sq] at lt2
    simpa only [Q,zero_sub,neg_sq] using lt2
  have rad : |p.x| < 7/50 ∧ |p.y| < 7/50 := by
    rw [abs_lt,abs_lt]
    have x : p.x^2 < (7/50:ℝ)^2 := by linarith [sq_nonneg p.y,sq_nonneg (10+6/25-p.z)]
    have y : p.y^2 < (7/50:ℝ)^2 := by linarith [sq_nonneg p.x,sq_nonneg (10+6/25-p.z)]
    constructor <;> constructor <;> nlinarith
  have ab := abs_lt.mp rad.1
  have ac := abs_lt.mp rad.2
  have cap : peak p.x p.y ≤ 2*|p.x-p.y| := by
    unfold peak
    apply max_le (by positivity)
    exact (min_le_left _ _).trans (by linarith [le_abs_self (p.x-p.y)])
  have bowMin : 2/5 ≤ bow p.x p.y := by
    unfold bow
    have u : |p.x-p.y| ≤ 7/25 := abs_le.mpr ⟨by linarith,by linarith⟩
    linarith [sq_nonneg (10+6/25-p.z)]
  have top := hp.2
  unfold height a at top
  have diff : 61/250 ≤ |p.x|+|p.y|+(10+6/25-p.z) := by
    have c : peak p.x p.y-(p.x-p.y) ≤ |p.x-p.y| := by
      unfold peak
      rw [sub_le_iff_le_add]
      apply max_le
      · linarith [neg_le_abs (p.x-p.y)]
      · exact (min_le_left _ _).trans (by linarith [le_abs_self (p.x-p.y)])
    have sub := abs_sub_le p.x 0 p.y
    rw [sub_zero,zero_sub,abs_neg] at sub
    linarith
  have cs : (|p.x|+|p.y|+(10+6/25-p.z))^2 ≤ 3*(p.x^2+p.y^2+(10+6/25-p.z)^2) := by
    have z := sq_abs p.x
    have y := sq_abs p.y
    linarith only [z,y,sq_nonneg (|p.x|-|p.y|),sq_nonneg (|p.x|-(10+6/25-p.z)),
      sq_nonneg (|p.y|-(10+6/25-p.z))]
  linarith [pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 61/250) diff 2]

theorem opposite : D (shape a 1) Q < tau ∧ tau ≤ D (shape (-a) 1) Q ∧
    ∀ q, |D (shape a 0) q-D (shape 0 0) q| ≤ a ∧
      |D (shape (-a) 0) q-D (shape 0 0) q| ≤ a :=
  ⟨fail_high,pass_low,fun q => ⟨common a (by norm_num [a]) q,common (-a) (by norm_num [a]) q⟩⟩

end Bent15
end

#print axioms Bent15.nodal
#print axioms Bent15.range
#print axioms Bent15.pre_delta
#print axioms Bent15.vertical
#print axioms Bent15.common
#print axioms Bent15.fail_high
#print axioms Bent15.pass_low
#print axioms Bent15.opposite
