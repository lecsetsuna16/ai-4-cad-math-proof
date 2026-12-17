import ProbeDesign
/-! The original two-parameter family. These are checks on measurement
plans emitted by the continuous search, not hypotheses of the search.
All lengths here are in millimetres. -/
set_option autoImplicit false
noncomputable section
open ProbeDesign CutShell VisibleCode
namespace ShellPlan
abbrev X := {p : Design // 194/5 ≤ p.1 ∧ p.1 ≤ 206/5 ∧ |p.2| ≤ 4/5}
def truth (h : ℝ) (x : X) := response h x.val

theorem limits (x : X) (u : Cmd) {k : ℝ} (size : |u.val| ≤ k) :
    194/5-4/5*k ≤ center x.val u ∧ center x.val u ≤ 206/5+4/5*k := by
  obtain ⟨a,b,c⟩ := x.property
  have m : |x.val.2*u.val| ≤ 4/5*k := by
    rw [abs_mul]
    exact mul_le_mul c size (abs_nonneg _) (by norm_num)
  obtain ⟨d,e⟩ := abs_le.mp m
  unfold center
  constructor <;> linarith

theorem valid_all (x : X) {h : ℝ} (ok : 0 ≤ h ∧ h ≤ 10) : regular h x.val := by
  intro u
  have b := limits x u u.property
  exact ⟨ok.1,ok.2,by linarith,by linarith⟩

def read (h z w : ℝ) (l r : Cmd) (i : Bool) (x : X) :=
  if i then truth h x (r,front w) else truth h x (l,front z)

theorem right_side (x : X) {h z : ℝ} (ok : 0 ≤ h ∧ h ≤ 10) (u : Cmd)
    (b : 0 ≤ z ∧ z ≤ 80) (a : z-h ≤ center x.val u ∧ center x.val u ≤ z) :
    truth h x (u,front z) = h-z+center x.val u := by
  change near h (center x.val u) (front z) = _
  rw [meridian (valid_all x ok u) _ b.1 b.2,depth,
      abs_of_nonneg (sub_nonneg.mpr a.2),max_eq_right (by linarith)]
  ring

theorem ramps (l r : Cmd) (k z w h eta : ℝ) 
    (ok : 0 ≤ h ∧ h ≤ 10) (kp : 0 < k) (ku : k ≤ 1)
    (lu : l.val = -k) (ru : r.val = k)
    (bz : 0 ≤ z ∧ z ≤ 80) (bw : 0 ≤ w ∧ w ≤ 80)
    (top : z-h ≤ 194/5-4/5*k ∧ 206/5+4/5*k ≤ z)
    (bot : w ≤ 194/5-4/5*k ∧ 206/5+4/5*k ≤ w+h) :
    adequate (read h z w l r) (fun _ => eta) (truth h) (eta/k) := by
  rw [criterion]
  intro x y same
  have a (p : X) : truth h p (l,front z) = h-z+center p.val l := by
    have range := limits p l (k:=k) (by rw [lu,abs_neg,abs_of_pos kp])
    exact right_side p ok _ bz ⟨by linarith,by linarith⟩
  have b (p : X) : truth h p (r,front w) = h+w-center p.val r := by
    have range := limits p r (k:=k) (by rw [ru,abs_of_pos kp])
    exact fixed_probe (valid_all p ok) r bw.1 bw.2 (by linarith) (by linarith)
  have v := same false
  have u := same true
  simp only [read,ite_false,Bool.false_eq_true,ite_true,a,b] at v u
  change ∀ i, |response h x.val i-response h y.val i| ≤ 2*(eta/k)
  apply (task_metric (valid_all x ok) (valid_all y ok)).mpr
  apply le_trans (min_le_right _ _)
  have e := signs (x.val.1-y.val.1) ((x.val.2-y.val.2)*k)
  have g : |x.val.1-y.val.1| + |(x.val.2-y.val.2)*k| ≤ 2*eta := by
    rw [← e]
    unfold center at u v
    rw [lu] at v
    rw [ru] at u
    rw [abs_le] at u v
    rw [max_le_iff,abs_le,abs_le]
    exact ⟨⟨by linarith,by linarith⟩,⟨by linarith,by linarith⟩⟩
  rw [abs_mul,abs_of_pos kp] at g
  rw [← mul_div_assoc,le_div_iff₀ kp]
  unfold d1
  nlinarith [mul_le_of_le_one_right (abs_nonneg (x.val.1-y.val.1)) ku]

def minus : Cmd := ⟨-(17/32),by norm_num⟩
def plus : Cmd := ⟨17/32,by norm_num⟩

theorem original :
    adequate (read 6 42 36 left right) (fun _ => 1/100) (truth 6) (1/100) := by
  simpa using ramps left right 1 42 36 6 (1/100)
    (by norm_num) (by norm_num) (by norm_num)
    rfl rfl (by norm_num) (by norm_num) (by norm_num) (by norm_num)

theorem narrower :
    adequate (read (13/4) (333/8) (307/8) minus plus)
      (fun _ => 1/100) (truth (13/4)) (8/425) := by
  have v := ramps minus plus (17/32) (333/8) (307/8) (13/4) (1/100)
    (by norm_num) (by norm_num) (by norm_num)
    rfl rfl (by norm_num) (by norm_num) (by norm_num) (by norm_num)
  norm_num at v ⊢
  exact v

theorem no_single_command {I : Type} (u : Cmd) (q : I → Point)
    (eta : I → ℝ) (noise : ∀ i, 0 ≤ eta i) (h : ℝ) (width : 1/10 < h) (hi : h ≤ 10) :
    ¬ adequate (fun i x => truth h x (u,q i)) eta (truth h) (1/20) := by
  have ok : 0 ≤ h ∧ h ≤ 10 := ⟨by linarith,hi⟩
  have h1 := abs_le.mp u.property
  let x : X := ⟨(40-4/5*u.val,4/5),by
    dsimp; exact ⟨by linarith,by linarith,by norm_num⟩⟩
  let y : X := ⟨(40+4/5*u.val,-(4/5)),by
    dsimp; exact ⟨by linarith,by linarith,by norm_num⟩⟩
  have ce : center x.val u = center y.val u := by dsimp [center,x,y];ring
  intro feasible
  have bound := (criterion _ _ _ _).mp feasible x y (by
    intro i
    change |near h (center x.val u) (q i)-near h (center y.val u) (q i)| ≤ 2*eta i
    rw [ce,sub_self,abs_zero]
    linarith [noise i])
  have small := (task_metric (e:=2*(1/20)) (valid_all x ok) (valid_all y ok)).mp bound
  rcases min_le_iff.mp small with fail|bad
  · linarith
  · change |(40-4/5*u.val)-(40+4/5*u.val)|+|4/5- -(4/5)| ≤ 2*(1/20) at bad
    norm_num at bad
    linarith [abs_nonneg ((40:ℝ)-4/5*u.val-(40+4/5*u.val))]

end ShellPlan
end

#print axioms ShellPlan.limits
#print axioms ShellPlan.valid_all
#print axioms ShellPlan.right_side
#print axioms ShellPlan.ramps
#print axioms ShellPlan.original
#print axioms ShellPlan.narrower
#print axioms ShellPlan.no_single_command
