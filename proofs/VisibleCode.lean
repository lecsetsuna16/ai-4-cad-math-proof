import CutShell
/-! Final answers may depend on both command and query. One finite label
is selected on the basis of the complete initial record, once and for all. -/
set_option autoImplicit false
noncomputable section
open scoped Classical
open CutShell
namespace VisibleCode

section General
variable {X Y I : Type} (O : Y → X → Prop) (f : X → I → ℝ)

def Code (m : ℕ) (eps : ℝ) :=
  ∃ (enc : Y → Fin m) (dec : Fin m → I → ℝ),
    ∀ y x, O y x → ∀ i, |dec (enc y) i - f x i| ≤ eps

theorem diameter (m : ℕ) (eps : ℝ) :
    Code O f m eps ↔
    ∃ enc : Y → Fin m, ∀ y z, enc y = enc z →
      ∀ x w, O y x → O z w → ∀ i, |f x i-f w i| ≤ 2*eps := by
  constructor
  · rintro ⟨enc,dec,ok⟩
    refine ⟨enc,?_⟩
    intro y z h x w a b i
    have r := ok y x a i
    rw [h] at r
    obtain ⟨l1,u1⟩ := abs_le.mp r
    obtain ⟨l2,u2⟩ := abs_le.mp (ok z w b i)
    exact abs_le.mpr ⟨by linarith,by linarith⟩
  · rintro ⟨enc,ok⟩
    let obs (s : X × I) (v : Fin m × I) :=
      ∃ y, O y s.1 ∧ (enc y,s.2) = v
    have goal : Recovery.Achieves obs (fun p => f p.1 p.2) eps := by
      rw [Recovery.scalar_iff]
      rintro ⟨x,i⟩ ⟨w,j⟩ v ⟨y,a,rfl⟩ ⟨z,b,eq⟩
      change (enc z,j) = (enc y,i) at eq
      obtain ⟨h,rfl⟩ := Prod.mk.inj eq
      exact ok y z h.symm x w a b _
    obtain ⟨read,hread⟩ := goal
    exact ⟨enc,fun m i => read (m,i),fun y x a i =>
      hread (x,i) (enc y,i) ⟨y,a,rfl⟩⟩
end General

abbrev Design := ℝ × ℝ
abbrev Cmd := {u : ℝ // |u| ≤ 1}
def left : Cmd := ⟨-1,by norm_num⟩
def right : Cmd := ⟨1,by norm_num⟩
def center (x : Design) (u : Cmd) := x.1 + x.2*u.val
def regular (h : ℝ) (x : Design) := ∀ u, valid h (center x u)
def response (h : ℝ) (x : Design) (i : Cmd × Point) :=
  near h (center x i.1) i.2
def d1 (x y : Design) := |x.1-y.1|+|x.2-y.2|

theorem signs (a b : ℝ) : max |a-b| |a+b| = |a|+|b| := by
  simp only [abs_eq_max_neg,max_def]
  split_ifs <;> linarith

theorem endpoints (x y : Design) :
    max |center x left-center y left| |center x right-center y right| = d1 x y := by
  rw [show center x left-center y left = (x.1-y.1)-(x.2-y.2) by
      unfold center left;dsimp;ring,
    show center x right-center y right = (x.1-y.1)+(x.2-y.2) by
      unfold center right;dsimp;ring]
  exact signs _ _

theorem bounded (x y : Design) (u : Cmd) :
    |center x u-center y u| ≤ d1 x y := by
  rw [show center x u-center y u = (x.1-y.1)+(x.2-y.2)*u.val by
    unfold center;ring]
  apply (abs_add_le _ _).trans
  rw [abs_mul]
  exact add_le_add le_rfl (mul_le_of_le_one_right (abs_nonneg _) u.property)

theorem task_metric {h e : ℝ} {x y : Design} (a : regular h x) (b : regular h y) :
    (∀ i, |response h x i-response h y i| ≤ e) ↔ min h (d1 x y) ≤ e := by
  constructor
  · intro all
    have step (u : Cmd) :=
      (at_fixed_command (e:=e) (a u) (b u)).mp (fun p => all (u,p))
    rw [← endpoints x y]
    rcases le_total |center x left-center y left| |center x right-center y right| with l|r
    · rw [max_eq_right l]; exact step right
    · rw [max_eq_left r]; exact step left
  · rintro bound ⟨u,p⟩
    exact (at_fixed_command (e:=e) (a u) (b u)).mpr
      ((min_le_min le_rfl (bounded x y u)).trans bound) p

theorem fixed_probe {h z : ℝ} {x : Design} (a : regular h x) (u : Cmd)
    (lz : 0 ≤ z) (uz : z ≤ 80) (l : z ≤ center x u) (r : center x u ≤ z+h) :
    response h x (u,front z) = h+z-center x u := by
  change near h (center x u) (front z) = _
  rw [meridian (a u) z lz uz,depth,abs_of_nonpos (sub_nonpos.mpr l),
      max_eq_right (by linarith)]
  ring

variable {Y S : Type}
def Window (d t x : Design) : Prop :=
  t.1 ≤ x.1 ∧ x.1 ≤ t.1+d.1 ∧ t.2 ≤ x.2 ∧ x.2 ≤ t.2+d.2

theorem far {a b x y d : ℝ} (hx : a ≤ x ∧ x ≤ a+d) (hy : b ≤ y ∧ y ≤ b+d) :
    |x-y| ≤ |a-b|+d := by
  rw [abs_le]
  constructor <;> linarith [le_abs_self (a-b),neg_le_abs (a-b)]

theorem attain (a b : ℝ) {d : ℝ} (pos : 0 ≤ d) :
    ∃ x y, (a ≤ x ∧ x ≤ a+d) ∧ (b ≤ y ∧ y ≤ b+d) ∧ |x-y| = |a-b|+d := by
  rcases le_total a b with l|r
  · refine ⟨a,b+d,⟨le_rfl,by linarith⟩,⟨by linarith,le_rfl⟩,?_⟩
    rw [abs_of_nonpos (by linarith : a-(b+d) ≤ 0),abs_of_nonpos (sub_nonpos.mpr l)]
    ring
  · refine ⟨a+d,b,⟨by linarith,le_rfl⟩,⟨le_rfl,by linarith⟩,?_⟩
    rw [abs_of_nonneg (by linarith : 0 ≤ a+d-b),abs_of_nonneg (sub_nonneg.mpr r)]
    ring

theorem corners {d : Design} (pos : 0 ≤ d.1 ∧ 0 ≤ d.2) (a b : Design) :
    ∃ x y, Window d a x ∧ Window d b y ∧ d1 x y = d1 a b + (d.1+d.2) := by
  obtain ⟨x,y,l,r,k⟩ := attain a.1 b.1 pos.1
  obtain ⟨v,w,t,s,e⟩ := attain a.2 b.2 pos.2
  refine ⟨(x,v),(y,w),⟨l.1,l.2,t⟩,⟨r.1,r.2,s⟩,?_⟩
  simp only [d1,k,e]
  ring

/-- Windows are cofinal in both directions under inclusion. This handles
clipped error boxes, exact observations and omitted coordinates. -/
theorem box_budget {h eps : ℝ} (O : Y → Design → Prop) (t : S → Design) (d : Design)
    (pos : 0 ≤ d.1 ∧ 0 ≤ d.2) (reg : ∀ y x, O y x → regular h x)
    (small : ∀ y, ∃ a, ∀ x, O y x → Window d (t a) x)
    (full : ∀ a, ∃ y, ∀ x, Window d (t a) x → O y x)
    (fine : 2*eps < h) (m : ℕ) :
    Code O (response h) m eps ↔ ∃ g : S → Fin m,
      ∀ a b, g a = g b → d1 (t a) (t b) ≤ 2*eps-(d.1+d.2) := by
  rw [diameter]
  constructor
  · rintro ⟨enc,ok⟩
    refine ⟨fun a => enc (full a).choose,?_⟩
    intro a b eq
    obtain ⟨x,y,hx,hy,k⟩ := corners pos (t a) (t b)
    have vx := (full a).choose_spec x hx
    have vy := (full b).choose_spec y hy
    have z := (task_metric (reg _ _ vx) (reg _ _ vy)).mp (ok _ _ eq _ _ vx vy)
    rcases min_le_iff.mp z with bad|good
    · exact ((not_le.mpr fine) bad).elim
    · linarith
  · rintro ⟨g,bound⟩
    refine ⟨fun y => g (small y).choose,?_⟩
    intro y z eq x w hx hw
    apply (task_metric (reg _ _ hx) (reg _ _ hw)).mpr
    apply le_trans (min_le_right _ _)
    obtain ⟨u,v,k⟩ := (small y).choose_spec x hx
    obtain ⟨a,b,c⟩ := (small z).choose_spec w hw
    have r := bound _ _ eq
    unfold d1 at r ⊢
    linarith [far ⟨u,v⟩ ⟨a,b⟩,far k c]

end VisibleCode
end

#print axioms VisibleCode.diameter
#print axioms VisibleCode.signs
#print axioms VisibleCode.endpoints
#print axioms VisibleCode.bounded
#print axioms VisibleCode.task_metric
#print axioms VisibleCode.fixed_probe
#print axioms VisibleCode.far
#print axioms VisibleCode.attain
#print axioms VisibleCode.corners
#print axioms VisibleCode.box_budget
