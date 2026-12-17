import Recovery
import Mathlib.Data.Real.Sqrt
/-! Round 10. Closed material of a radially through-cut cylindrical shell.
All coordinates and distances are in mm. The task is the Euclidean distance
of an arbitrary world point to the material, at a visible command in [-1,1]. -/
set_option autoImplicit false
noncomputable section
namespace CutShell

structure Point where
  x : ℝ
  y : ℝ
  z : ℝ

def base (p : Point) :=
  36^2 ≤ p.x^2+p.y^2 ∧ p.x^2+p.y^2 ≤ 40^2 ∧ 0 ≤ p.z ∧ p.z ≤ 80

def material (h c : ℝ) (p : Point) :=
  base p ∧ (p.x ≤ 30 ∨ h ≤ |p.z-c|)

def valid (h c : ℝ) := 0 ≤ h ∧ h ≤ 10 ∧ h ≤ c ∧ c ≤ 80-h

def dist (p q : Point) :=
  Real.sqrt ((p.x-q.x)^2+(p.y-q.y)^2+(p.z-q.z)^2)

def front (z : ℝ) : Point := ⟨40,0,z⟩

def values (h c : ℝ) (p : Point) : Set ℝ :=
  {d | ∃ q, material h c q ∧ dist p q = d}

def near (h c : ℝ) (p : Point) := sInf (values h c p)

def depth (h c z : ℝ) := max 0 (h-|z-c|)

variable {h c e : ℝ}

theorem actual (p : Point) : (values h c p).Nonempty := by
  refine ⟨_,⟨⟨-40,0,0⟩,?_,rfl⟩⟩
  norm_num [material,base]

theorem near_le {p q : Point} (qok : material h c q) : near h c p ≤ dist p q := by
  apply csInf_le _ (show dist p q ∈ values h c p from ⟨q,qok,rfl⟩)
  refine ⟨0,?_⟩
  rintro d ⟨w,_,rfl⟩
  exact Real.sqrt_nonneg _

theorem coord (p q : Point) :
    |p.x-q.x| ≤ dist p q ∧ |p.z-q.z| ≤ dist p q := by
  constructor <;> apply Real.le_sqrt_of_sq_le <;> rw [sq_abs] <;>
    nlinarith [sq_nonneg (p.x-q.x),sq_nonneg (p.y-q.y),sq_nonneg (p.z-q.z)]

theorem slide (p q r : Point) (x : r.x = q.x) (y : r.y = q.y) :
    dist p r ≤ dist p q + |q.z-r.z| := by
  have zz := (coord p q).2
  have tri : |p.z-r.z| ≤ |p.z-q.z|+|q.z-r.z| := abs_sub_le _ _ _
  have sq : (p.z-r.z)^2 ≤ (|p.z-q.z|+|q.z-r.z|)^2 := by
    rw [← sq_abs]
    exact pow_le_pow_left₀ (abs_nonneg _) tri _
  have eq : dist p q ^ 2 = (p.x-q.x)^2+(p.y-q.y)^2+(p.z-q.z)^2 :=
    Real.sq_sqrt (by positivity)
  unfold dist at zz eq ⊢
  rw [Real.sqrt_le_iff,x,y]
  refine ⟨by positivity,?_⟩
  nlinarith [sq_abs (p.z-q.z),mul_le_mul_of_nonneg_right zz (abs_nonneg (q.z-r.z))]

theorem move (ok : valid h c) (p : Point) (inBase : base p) :
    ∃ q, material h c q ∧ q.x = p.x ∧ q.y = p.y ∧ |p.z-q.z| ≤ depth h c p.z := by
  obtain ⟨lo,_,a,b⟩ := ok
  obtain ⟨ri,ro,l,u⟩ := inBase
  by_cases keep : h ≤ |p.z-c|
  · exact ⟨p,⟨⟨ri,ro,l,u⟩,.inr keep⟩,rfl,rfl,
        by rw [sub_self,abs_zero]; exact le_max_left _ _⟩
  have small := lt_of_not_ge keep
  rcases le_total c p.z with pos|neg
  · refine ⟨⟨p.x,p.y,c+h⟩,⟨⟨ri,ro,?_,?_⟩,.inr ?_⟩,rfl,rfl,?_⟩
    · dsimp;linarith
    · dsimp;linarith
    · change h ≤ |c+h-c|
      rw [show c+h-c=h by ring,abs_of_nonneg lo]
    · change |p.z-(c+h)| ≤ max 0 (h-|p.z-c|)
      rw [abs_of_nonneg (sub_nonneg.mpr pos)] at small ⊢
      rw [abs_of_nonpos (show p.z-(c+h) ≤ 0 by linarith)]
      exact le_trans (by linarith : -(p.z-(c+h)) ≤ h-(p.z-c)) (le_max_right _ _)
  · refine ⟨⟨p.x,p.y,c-h⟩,⟨⟨ri,ro,?_,?_⟩,.inr ?_⟩,rfl,rfl,?_⟩
    · dsimp;linarith
    · dsimp;linarith
    · change h ≤ |c-h-c|
      rw [show c-h-c= -h by ring,abs_neg,abs_of_nonneg lo]
    · change |p.z-(c-h)| ≤ max 0 (h-|p.z-c|)
      rw [abs_of_nonpos (sub_nonpos.mpr neg)] at small ⊢
      rw [abs_of_nonneg (show 0 ≤ p.z-(c-h) by linarith)]
      exact le_trans (by linarith : p.z-(c-h) ≤ h- -(p.z-c)) (le_max_right _ _)

theorem meridian (ok : valid h c) (z : ℝ) (lz : 0 ≤ z) (uz : z ≤ 80) :
    near h c (front z) = depth h c z := by
  apply le_antisymm
  · obtain ⟨q,mat,x,y,cost⟩ := move ok (front z) (by norm_num [base,front,lz,uz])
    apply (near_le mat).trans
    unfold dist
    rw [x,y,sub_self,sub_self,zero_pow (by decide : 2 ≠ 0),zero_add,zero_add,
      Real.sqrt_sq_eq_abs]
    exact cost
  · apply le_csInf (actual (front z))
    rintro v ⟨q,mat,rfl⟩
    have nn : 0 ≤ dist (front z) q := Real.sqrt_nonneg _
    refine max_le nn ?_
    have k := coord (front z) q
    change |40-q.x| ≤ dist (front z) q ∧ |z-q.z| ≤ dist (front z) q at k
    rcases mat.2 with back|edge
    · linarith [le_abs_self (40-q.x),ok.2.1,abs_nonneg (z-c)]
    · have tri := abs_sub_le q.z z c
      rw [abs_sub_comm q.z z] at tri
      linarith

theorem one_way {c' : ℝ} (ok : valid h c') (p : Point) :
    near h c' p - min h |c-c'| ≤ near h c p := by
  apply le_csInf (actual p)
  rintro d ⟨q,mat,rfl⟩
  rcases mat with ⟨b,back|edge⟩
  · have k : near h c' p ≤ dist p q := near_le ⟨b,.inl back⟩
    exact (sub_le_self _ (le_min ok.1 (abs_nonneg _))).trans k
  · obtain ⟨r,hr,x,y,small⟩ := move ok q b
    have tri := abs_sub_le q.z c' c
    rw [abs_sub_comm c' c] at tri
    have cost : depth h c' q.z ≤ min h |c-c'| := by
      apply max_le (le_min ok.1 (abs_nonneg _))
      exact le_min (sub_le_self _ (abs_nonneg _)) (by linarith)
    linarith [near_le (p:=p) hr,slide p q r x y]

theorem at_fixed_command {c' : ℝ} (a : valid h c) (b : valid h c') :
    (∀ p, |near h c p-near h c' p| ≤ e) ↔ min h |c-c'| ≤ e := by
  constructor
  · intro f
    have z := f (front c)
    have lo := a.1.trans a.2.2.1
    have hi : c ≤ 80 := by linarith [a.2.2.2,a.1]
    rw [meridian a c lo hi,meridian b c lo hi,depth,sub_self,abs_zero,
      sub_zero,max_eq_right a.1,depth] at z
    apply le_trans _ ((le_abs_self _).trans z)
    rcases le_total h |c-c'| with l|l
    · rw [max_eq_left (sub_nonpos.mpr l),sub_zero]; exact min_le_left _ _
    · rw [max_eq_right (sub_nonneg.mpr l)];linarith [min_le_right h |c-c'|]
  · intro k p
    have f := one_way (c:=c) b p
    have r := one_way (c:=c') a p
    rw [abs_sub_comm c' c] at r
    exact abs_le.mpr ⟨by linarith,by linarith⟩

end CutShell
end

#print axioms CutShell.actual
#print axioms CutShell.near_le
#print axioms CutShell.coord
#print axioms CutShell.slide
#print axioms CutShell.move
#print axioms CutShell.meridian
#print axioms CutShell.one_way
#print axioms CutShell.at_fixed_command
