import StaticShell
import Mathlib.Logic.Equiv.Fin.Basic

/-! Exporting a static shape coordinate and one auxiliary symbol.
The symbol may depend on BOTH coordinates. The record (a,symbol) is then
compressed again into one of finitely many labels. The decoder sees the
command and point, never the original record. -/
noncomputable section
set_option autoImplicit false
open scoped Classical
open CutShell VisibleCode StaticShell
namespace ExportField
variable {k m : ℕ} {a0 W B h eps : ℝ}

def inBox (a0 W B : ℝ) (x : Design) : Prop :=
  a0 ≤ x.1 ∧ x.1 ≤ a0+W ∧ |x.2| ≤ B

def tagged (a0 W B : ℝ) (tag : Design → Fin k) (y : ℝ × Fin k) (x : Design) :=
  inBox a0 W B x ∧ (x.1,tag x) = y

theorem hit_twice (F : Fin (k+1) → Fin k) :
    ∃ i j, (i.val:ℝ)+1 ≤ j.val ∧ F i = F j := by
  obtain ⟨i,j,d,e⟩ := Fintype.exists_ne_map_eq_of_card_lt F (by simp)
  have ne : i.val ≠ j.val := fun v => d (Fin.ext v)
  rcases lt_or_gt_of_ne ne with t|t
  · exact ⟨i,j,by exact_mod_cast (show i.val+1 ≤ j.val from t),e⟩
  · exact ⟨j,i,by exact_mod_cast (show j.val+1 ≤ i.val from t),e.symm⟩

theorem tag_lower (length : 0 < W) (noise : 0 < eps)
    (hh : 0 ≤ h ∧ h ≤ 10) (low : h ≤ a0-B) (high : a0+W+B ≤ 80-h)
    (fine : 2*eps < h) (tag : Design → Fin k) (pos : 0 < m)
    (fit : Code (tagged a0 W B tag) (response h) m eps) :
    2*B < k*(2*eps) := by
  by_contra! width
  obtain ⟨enc,good⟩ := (diameter _ _ _ _).mp fit
  let x (t : Seg W) (i : Fin (k+1)) : Design := (a0+t.val,-B+i.val*(2*eps))
  have inside (t : Seg W) (i : Fin (k+1)) : inBox a0 W B (x t i) := by
    have bound : (i.val:ℝ) ≤ k := by exact_mod_cast (Nat.le_of_lt_succ i.isLt)
    obtain ⟨l,r⟩ := t.property
    unfold inBox x
    simp only [abs_le]
    exact ⟨by linarith,by linarith,by nlinarith [Nat.cast_nonneg (α:=ℝ) i.val],
      by nlinarith⟩
  let y (t : Seg W) (i : Fin (k+1)) := ((x t i).1,tag (x t i))
  have ok (t : Seg W) (i : Fin (k+1)) : tagged a0 W B tag (y t i) (x t i) :=
    ⟨inside t i,rfl⟩
  have validX (t : Seg W) (i : Fin (k+1)) : regular h (x t i) :=
    regular_record (eta:=0) hh low high (x t i).1 (x t i)
      ⟨(inside t i).1,(inside t i).2.1,(inside t i).2.2,by simp⟩
  choose i j spec using (fun t : Seg W => hit_twice (fun u => tag (x t u)))
  let f (t : Seg W) := enc (y t (i t))
  have same (t : Seg W) : enc (y t (j t)) = f t := by
    apply congrArg enc
    exact Prod.ext rfl (spec t).2.symm
  have bound (t z : Seg W) (eq : f t = f z) :
      |t.val-z.val| + ((x z (j z)).2-(x t (i t)).2) ≤ 2*eps := by
    have lab : enc (y t (i t)) = enc (y z (j z)) := eq.trans (same z).symm
    have g := (task_metric (validX t (i t)) (validX z (j z))).mp
      (good _ _ lab _ _ (ok t _) (ok z _))
    have upper := (min_le_iff.mp g).resolve_left (not_le.mpr fine)
    unfold d1 at upper
    rw [show (x t (i t)).1 - (x z (j z)).1 = t.val-z.val by
      unfold x;dsimp;ring] at upper
    exact le_trans (add_le_add le_rfl (by
      rw [abs_sub_comm]; exact le_abs_self _)) upper
  have gap (t : Seg W) : 2*eps ≤ (x t (j t)).2-(x t (i t)).2 := by
    dsimp [x]
    nlinarith [(spec t).1]
  have collapsed : ∃ g : Seg W → Fin m, ∀ t z, g t = g z → |t.val-z.val| ≤ 0 := by
    refine ⟨f,?_⟩
    intro t z e
    have v := bound z t e.symm
    rw [abs_sub_comm z.val t.val] at v
    linarith [bound t z e,gap t,gap z]
  have bad := (line_budget length.le pos).mp collapsed
  linarith

theorem tag_upper (length : 0 < W) (kp : 0 < k) (b : 0 ≤ B)
    (hh : 0 ≤ h ∧ h ≤ 10) (low : h ≤ a0-B) (high : a0+W+B ≤ 80-h)
    (size : 2*B < k*(2*eps)) :
    ∃ tag : Design → Fin k, ∃ m : ℕ, 0 < m ∧
      Code (tagged a0 W B tag) (response h) m eps := by
  have pk : 0 < (k:ℝ) := by exact_mod_cast kp
  let step := 2*B/(k:ℝ)
  have id : (k:ℝ)*step = 2*B := by unfold step;field_simp
  have slack : 0 < 2*eps-step := by nlinarith
  obtain ⟨n,big⟩ := exists_nat_gt (W/(2*eps-step))
  have np : 0 < n := by
    exact_mod_cast (show (0:ℝ) < n from (div_pos length slack).trans big)
  have budget : W ≤ n*(2*eps-step) := ((div_lt_iff₀ slack).mp big).le
  obtain ⟨F,safeF⟩ := (line_budget length.le np).mpr budget
  obtain ⟨G,safeG⟩ := (line_budget (by linarith : 0 ≤ 2*B) kp).mpr id.ge
  let clamp (u v : ℝ) (hv : 0 ≤ v) : Seg v :=
    ⟨max 0 (min u v),le_max_left _ _,max_le hv (min_le_right _ _)⟩
  have keep (u v : ℝ) (hv : 0 ≤ v) (a : 0 ≤ u) (d : u ≤ v) :
      (clamp u v hv).val = u := by simp [clamp,min_eq_left d,max_eq_right a]
  let left (u : ℝ) := clamp (u-a0) W length.le
  let right (u : ℝ) := clamp (u+B) (2*B) (by linarith)
  let tag (x : Design) := G (right x.2)
  refine ⟨tag,n*k,Nat.mul_pos np kp,?_⟩
  rw [diameter]
  refine ⟨fun y => finProdFinEquiv (F (left y.1),y.2),?_⟩
  rintro y z eq x w ⟨hx,rfl⟩ ⟨hw,rfl⟩
  have reg (p : Design) (a : inBox a0 W B p) : regular h p :=
    regular_record (eta:=0) hh low high p.1 p ⟨a.1,a.2.1,a.2.2,by simp⟩
  apply (task_metric (reg x hx) (reg w hw)).mpr
  apply le_trans (min_le_right _ _)
  obtain ⟨fe,ge⟩ := Prod.mk.inj (finProdFinEquiv.injective eq)
  have first := safeF (left x.1) (left w.1) fe
  have second := safeG (right x.2) (right w.2) ge
  obtain ⟨l1,u1,b1⟩ := hx
  obtain ⟨l2,u2,b2⟩ := hw
  rw [abs_le] at b1 b2
  unfold left at first
  unfold right at second
  rw [keep _ _ length.le (by linarith) (by linarith),keep _ _ length.le (by linarith) (by linarith),
    sub_sub_sub_cancel_right] at first
  have nonneg : 0 ≤ 2*B := by linarith
  rw [keep _ _ nonneg (by linarith) (by linarith),keep _ _ nonneg (by linarith) (by linarith),
    add_sub_add_right_eq_sub] at second
  unfold d1
  linarith

end ExportField
end

#print axioms ExportField.hit_twice
#print axioms ExportField.tag_lower
#print axioms ExportField.tag_upper
