import DecisiveProbes
/-! Recovery of the full start interval without a sign condition on
the inverse matrix. The none coordinate is the targeted knot and
some i is the centre at the command of probe i. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 650000
open Finset CutShell DecisiveProbes
open scoped Classical
namespace BlendKnot
abbrev Curve (I : Type) := Option I → ℝ
variable {I : Type} {K : Curve I → Prop} {w Z : I → ℝ} {h r R a : ℝ}

def mix (x y : Curve I) (c : ℝ) : Curve I :=
  fun j => x j + c*(y j - x j)
def closed (S : Curve I → Prop) : Prop :=
  ∀ x y, S x → S y → ∀ c, 0 ≤ c → c ≤ 1 → S (mix x y c)
def same (S : Curve I → Prop) (w : I → ℝ) : Prop :=
  ∀ x, S x → ∀ i, w i = 1 → x (some i) = x none
def translation (S : Curve I → Prop) (a r : ℝ) : Prop :=
  ∃ x y, S x ∧ S y ∧ x none = a ∧ ∀ j, y j-x j = r
def isolated (S : Curve I → Prop) (w : I → ℝ) (r R : ℝ) : Prop :=
  ∀ t, r < t → t < R → ∃ x y, S x ∧ S y ∧ y none-x none = t ∧
    ∀ i, y (some i)-x (some i) = w i*t
def safe (S : Curve I → Prop) (Z : I → ℝ) (h r : ℝ) : Prop :=
  ∀ x y, S x → S y → r < y none-x none →
    ∃ i, r < |depth h (x (some i)) (Z i)-depth h (y (some i)) (Z i)|

theorem lip (x y h z : ℝ) : |depth h x z-depth h y z| ≤ |x-y| := by
  have l := abs_sub_le z x y
  have u := abs_sub_le z y x
  rw [abs_sub_comm y x] at u
  have nn := abs_nonneg (x-y)
  unfold depth
  rw [abs_le]
  simp only [max_def]
  split_ifs <;> constructor <;> linarith

theorem shy [Fintype I] (unit : ∀ i, w i ≤ 1) (pos : 0 < r) (room : r < R) :
    ∃ t, r < t ∧ t < R ∧ ∀ i, w i ≠ 1 → w i*t ≤ r := by
  by_cases ne : ∃ i, w i ≠ 1
  · obtain ⟨k,hk⟩ := ne
    let U := univ.filter (fun i => w i ≠ 1)
    obtain ⟨j,mem,top⟩ := exists_max_image U w ⟨k,by simp [U,hk]⟩
    have jn := (mem_filter.mp mem).2
    have jl := lt_of_le_of_ne (unit j) jn
    let t := r+min ((R-r)/2) ((1-w j)*r/2)
    have gt : r < t := by
      apply lt_add_of_pos_right
      apply lt_min
      · linarith
      · exact half_pos (mul_pos (sub_pos.mpr jl) pos)
    have lt : t < R := by
      unfold t
      linarith [min_le_left ((R-r)/2) ((1-w j)*r/2)]
    refine ⟨t,gt,lt,?_⟩
    intro i bad
    have up := top i (show i ∈ U by simp [U,bad])
    apply (mul_le_mul_of_nonneg_right up (pos.trans gt).le).trans
    have sm : t ≤ r+(1-w j)*r/2 := add_le_add le_rfl (min_le_right _ _)
    nlinarith [mul_nonneg (sub_nonneg.mpr (unit j)) (sub_nonneg.mpr gt.le)]
  · exact ⟨(r+R)/2,by linarith,by linarith,fun i hi => (ne ⟨i,hi⟩).elim⟩

theorem bridge [Fintype I] (cv : closed K) (eq : same K w)
    (unit : ∀ i, 0 ≤ w i ∧ w i ≤ 1) (pos : 0 < r) (room : r < R)
    (base : translation K a r) (spec : isolated K w r R)
    (valid : safe K Z h r) : Limiting w Z a h r := by
  obtain ⟨t,gt,lt,sm⟩ := shy (fun i => (unit i).2) pos room
  obtain ⟨x,y,hx,hy,ax,shift⟩ := base
  obtain ⟨u,v,hu,hv,move,shape⟩ := spec t gt lt
  have ay : y none = a+r := by linarith [shift none]
  intro e ep
  let B := |u none-x none|+|v none-y none|
  have nn : 0 ≤ B := add_nonneg (abs_nonneg _) (abs_nonneg _)
  let c := min 1 (e/(B+1))
  have cp : 0 < c := lt_min one_pos (div_pos ep (by linarith))
  have cu : c ≤ 1 := min_le_left _ _
  have tiny : c*B < e := by
    have hle : c ≤ e/(B+1) := min_le_right _ _
    linarith [(le_div_iff₀ (by linarith : 0 < B+1)).mp hle]
  let X := mix x u c
  let Y := mix y v c
  have inX : K X := cv _ _ hx hu _ cp.le cu
  have inY : K Y := cv _ _ hy hv _ cp.le cu
  have step (j : Option I) : Y j-X j = (1-c)*r+c*(v j-u j) := by
    dsimp [X,Y,mix]
    rw [← shift j];ring
  have large : r < Y none-X none := by
    rw [step,move]
    nlinarith [mul_pos cp (sub_pos.mpr gt)]
  obtain ⟨i,hit⟩ := valid X Y inX inY large
  have atKnot : w i = 1 := by
    by_contra bad
    have far := hit.trans_le (lip _ _ _ _)
    rw [abs_sub_comm,step,shape] at far
    have lo := mul_nonneg (sub_nonneg.mpr cu) pos.le
    have hi := mul_nonneg cp.le (mul_nonneg (unit i).1 (pos.trans gt).le)
    rw [abs_of_nonneg (add_nonneg lo hi)] at far
    nlinarith [mul_le_mul_of_nonneg_left (sm i bad) cp.le]
  refine ⟨i,by rw [atKnot];linarith,?_⟩
  intro _
  rw [eq _ inX i atKnot,eq _ inY i atKnot] at hit
  have perturb : |X none-a|+|Y none-(a+r)| < e := by
    rw [← ay,← ax]
    dsimp [X,Y,mix]
    rw [add_sub_cancel_left,add_sub_cancel_left,abs_mul,abs_mul,abs_of_pos cp]
    unfold B at tiny
    linarith
  have d1 := abs_le.mp (lip (X none) a h (Z i))
  have d2 := abs_le.mp (lip (Y none) (a+r) h (Z i))
  have d3 := abs_le.mp (le_rfl : |depth h a (Z i)-depth h (a+r) (Z i)| ≤ _)
  rcases lt_abs.mp hit with h1|h2 <;> linarith

theorem mandatory [Fintype I] (cv : closed K) (eq : same K w)
    (unit : ∀ i, 0 ≤ w i ∧ w i ≤ 1) (pos : 0 < r) (room : r < R)
    (base : translation K a r) (spec : isolated K w r R)
    (valid : safe K Z h r) :
    ∃ i, w i = 1 ∧ ((Z i-h ≤ a ∧ a ≤ Z i-r) ∨ (Z i ≤ a ∧ a ≤ Z i+h-r)) :=
  necessary (fun i => (unit i).2) pos (bridge cv eq unit pos room base spec valid)

end BlendKnot
end

#print axioms BlendKnot.lip
#print axioms BlendKnot.shy
#print axioms BlendKnot.bridge
#print axioms BlendKnot.mandatory
