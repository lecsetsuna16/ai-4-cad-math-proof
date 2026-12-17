import GraphProbe
/-! One 2 mm square, y reflected on alternating cells.
The hypotheses are envelopes established from the interpolation theorem.
The metric is Euclidean distance to the closed material. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 1200000
open GraphProbe CutShell
namespace SeamCell

def U : Domain := fun x y => |x| ≤ 1 ∧ |y| ≤ 1
def cap (x y : ℝ) := 1/500+(2-x^2-y^2)/100
def hi (g x y : ℝ) := 10+g*x+4/25-2/25*|x-y|
def lo (g x y : ℝ) := 10+g*x+2/25*|x+y|
def high (f : Field) (g : ℝ) := ∀ x y, U x y → |f x y-hi g x y| ≤ cap x y
def low (f : Field) (g : ℝ) := ∀ x y, U x y → |f x y-lo g x y| ≤ cap x y
def band (f : Field) (g : ℝ) :=
  ∀ x y, U x y → lo g x y-cap x y ≤ f x y ∧ f x y ≤ hi g x y+cap x y

variable {f k : Field} {g x y : ℝ} {p : Point}

theorem capBound (x y : ℝ) : cap x y ≤ 11/500 := by
  unfold cap
  linarith [sq_nonneg x,sq_nonneg y]

theorem toBand (eligible : high f g ∨ low f g) : band f g := by
  intro x y h
  have order : lo g x y ≤ hi g x y := by
    have a := abs_le.mp h.1
    have b := abs_le.mp h.2
    unfold lo hi
    rw [abs_eq_max_neg,abs_eq_max_neg]
    simp only [max_def]
    split_ifs <;> linarith
  rcases eligible with u|u <;> have d := abs_le.mp (u x y h) <;>
    constructor <;> linarith

theorem lead (x y : ℝ) :
    hi 2 x y + cap x y - (lo 2 (x+21/250) y - cap (x+21/250) y) ≤ 9/200 := by
  unfold hi lo
  linarith [capBound x y,capBound (x+21/250) y,abs_nonneg (x-y),abs_nonneg (x+21/250+y)]

theorem edge (x y : ℝ) (hx : x ≤ 1) (hy : |y| ≤ 1) :
    hi 2 x y+cap x y - (lo 2 1 y-cap 1 y) ≤ 9/200 := by
  have b := abs_le.mp hy
  unfold hi lo cap
  rw [abs_of_nonneg (by linarith : 0 ≤ 1+y)]
  nlinarith [le_abs_self (x-y),sq_nonneg y,sq_nonneg x]

/-- Any point of the possible upper solid has a match in every
compatible solid before flattening. No equality along the edge assumed. -/
theorem match_now (a : band f 2) (b : band k 2) (inside : solid U f p) :
    ∃ q, solid U k q ∧ dist p q ≤ 12/125 := by
  have c := a _ _ inside.1
  have x := abs_le.mp inside.1.1
  obtain ⟨t,mt,xt,front⟩ : ∃ t : ℝ, U t p.y ∧ |p.x-t| ≤ 21/250 ∧
      hi 2 p.x p.y+cap p.x p.y - (lo 2 t p.y-cap t p.y) ≤ 9/200 := by
    by_cases h : p.x+21/250 ≤ 1
    · exact ⟨_,⟨abs_le.mpr ⟨by linarith,h⟩,inside.1.2⟩,
        abs_le.mpr ⟨by linarith,by linarith⟩,lead _ _⟩
    · exact ⟨1,⟨by norm_num,inside.1.2⟩,abs_le.mpr ⟨by linarith,by linarith⟩,
        edge _ _ x.2 inside.1.2⟩
  have d := b _ _ mt
  have nn : 0 ≤ k t p.y := by
    have r := abs_le.mp mt.1
    unfold lo at d
    linarith [abs_nonneg (t+p.y),capBound t p.y]
  let z := min p.z (k t p.y)
  have zt : |p.z-z| ≤ 9/200 := by
    unfold z
    rcases le_total p.z (k t p.y) with l|l
    · rw [min_eq_left l];norm_num
    · rw [min_eq_right l,abs_of_nonneg (sub_nonneg.mpr l)]
      linarith [inside.2.2]
  refine ⟨⟨t,p.y,z⟩,⟨mt,le_min inside.2.1 nn,min_le_right _ _⟩,?_⟩
  have sq := pow_le_pow_left₀ (abs_nonneg _) xt 2
  have sq' := pow_le_pow_left₀ (abs_nonneg _) zt 2
  rw [sq_abs] at sq sq'
  unfold CutShell.dist
  rw [Real.sqrt_le_iff]
  refine ⟨by norm_num,?_⟩
  change (p.x-t)^2+(p.y-p.y)^2+(p.z-z)^2 ≤ _
  rw [sub_self];linarith

def query : Point := ⟨0,0,254/25⟩

theorem high_close (a : high f g) :
    ∃ p, solid U f p ∧ dist query p ≤ 11/500 := by
  have inside : U 0 0 := by norm_num [U]
  have h := abs_le.mp (a 0 0 inside)
  simp only [hi,cap] at h
  norm_num at h
  let z := min (254/25) (f 0 0)
  have e : 254/25-z ≤ 11/500 := by
    unfold z
    rcases le_total (254/25) (f 0 0) with m|m
    · rw [min_eq_left m];linarith
    · rw [min_eq_right m];linarith
  refine ⟨⟨0,0,z⟩,⟨inside,le_min (by norm_num) (by linarith),min_le_right _ _⟩,?_⟩
  unfold CutShell.dist
  dsimp [query]
  rw [sub_self,zero_pow (by decide : 2 ≠ 0),zero_add,zero_add,
    Real.sqrt_sq_eq_abs,abs_of_nonneg (sub_nonneg.mpr (min_le_left _ _))]
  exact e

theorem low_far (a : low f g) (gp : 0 ≤ g) (inside : solid U f p)
    {B : ℝ} (bp : 0 < B) (large : 1+(g+2/25)^2+(2/25)^2 ≤ B^2) :
    69/500 ≤ B * dist query p := by
  have top := (abs_le.mp (a _ _ inside.1)).2
  unfold lo at top
  let x := |p.x|
  let y := |p.y|
  let z := 254/25-p.z
  let t := g+2/25
  have h : 69/500 ≤ t*x+2/25*y+z := by
    dsimp [x,y,z,t]
    linarith [abs_add_le p.x p.y,capBound p.x p.y,inside.2.2,
      mul_le_mul_of_nonneg_left (le_abs_self p.x) gp]
  have sq : dist query p ^2 = x^2+y^2+z^2 := by
    rw [dsq]
    dsimp [query,x,y,z]
    rw [sq_abs,sq_abs];ring
  have k : (t*x+2/25*y+z)^2 ≤ (B*dist query p)^2 := by
    rw [mul_pow,sq]
    apply le_trans (b:=(1+t^2+(2/25)^2)*(x^2+y^2+z^2))
    · linarith only [sq_nonneg (x-t*z),sq_nonneg (y-2/25*z),sq_nonneg (t*y-2/25*x)]
    · exact mul_le_mul_of_nonneg_right large (by positivity)
  have nn := mul_nonneg bp.le (show 0 ≤ dist query p from Real.sqrt_nonneg _)
  nlinarith only [h,k,nn]

theorem now (a : low f 2) (inside : solid U f p) :
    23/400 ≤ dist query p := by
  linarith [low_far (B:=12/5) a (by norm_num) inside (by norm_num) (by norm_num)]

theorem flat (a : low f 0) (inside : solid U f p) :
    23/170 ≤ dist query p := by
  linarith [low_far (B:=51/50) a le_rfl inside (by norm_num) (by norm_num)]

theorem separate {u v : ℝ} (upper : u ≤ 11/500) (lower : 23/170 ≤ v) :
    2*(1/20) < v-u := by linarith

end SeamCell
end

#print axioms SeamCell.capBound
#print axioms SeamCell.toBand
#print axioms SeamCell.lead
#print axioms SeamCell.edge
#print axioms SeamCell.match_now
#print axioms SeamCell.high_close
#print axioms SeamCell.low_far
#print axioms SeamCell.now
#print axioms SeamCell.flat
#print axioms SeamCell.separate
