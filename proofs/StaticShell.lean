import VisibleCode
import Mathlib.Data.Fintype.Pigeonhole

/-! Exact label count criterion for a static shell record.
The opening centre a lies in [a0,a0+W], its readout error is at most eta.
No motion coefficient in [-B,B] can be ruled out by this record.
The common decoder can query the whole three-dimensional distance field. -/
set_option autoImplicit false
noncomputable section
open CutShell VisibleCode
open scoped Classical
namespace StaticShell

abbrev Seg (L : ℝ) := {x : ℝ // 0 ≤ x ∧ x ≤ L}

theorem bin {s : ℝ} (m : ℕ) (pos : 0 < m)
    (x : ℝ) (l : 0 ≤ x) (hi : x ≤ m*s) :
    ∃ i : Fin m, i.val*s ≤ x ∧ x ≤ i.val*s+s := by
  induction m with
  | zero => omega
  | succ m ih =>
    rw [Nat.cast_succ] at hi
    by_cases n : m = 0
    · subst m
      exact ⟨⟨0,by decide⟩,by norm_num;assumption,by simpa using hi⟩
    by_cases small : x ≤ m*s
    · obtain ⟨i,a,b⟩ := ih (by omega) small
      exact ⟨⟨i.val,by omega⟩,a,b⟩
    · exact ⟨⟨m,by omega⟩,(not_le.mp small).le,by dsimp;linarith⟩

theorem line_budget {L t : ℝ} {m : ℕ} (length : 0 ≤ L) (pos : 0 < m) :
    (∃ f : Seg L → Fin m, ∀ a b, f a = f b → |a.val-b.val| ≤ t) ↔
      L ≤ m*t := by
  have pm : 0 < (m:ℝ) := by exact_mod_cast pos
  let s := L/(m:ℝ)
  have ns : 0 ≤ s := div_nonneg length pm.le
  have exactLength : m*s = L := by
    unfold s
    field_simp
  constructor
  · rintro ⟨f,ok⟩
    let point (i : Fin (m+1)) : Seg L := ⟨i.val*s,by positivity,by
      rw [← exactLength]
      exact mul_le_mul_of_nonneg_right
        (Nat.cast_le.mpr (Nat.le_of_lt_succ i.isLt)) ns⟩
    obtain ⟨i,j,diff,eq⟩ := Fintype.exists_ne_map_eq_of_card_lt
      (fun i => f (point i)) (by simp)
    have apart : i.val ≠ j.val := fun h => diff (Fin.ext h)
    have see := abs_le.mp (ok (point i) (point j) eq)
    change -t ≤ i.val*s-j.val*s ∧ i.val*s-j.val*s ≤ t at see
    have wide : s ≤ t := by
      rcases lt_or_gt_of_ne apart with h|h
      · have k : (i.val:ℝ)+1 ≤ j.val := by exact_mod_cast (show i.val+1 ≤ j.val from h)
        nlinarith [mul_le_mul_of_nonneg_right k ns]
      · have k : (j.val:ℝ)+1 ≤ i.val := by exact_mod_cast (show j.val+1 ≤ i.val from h)
        nlinarith [mul_le_mul_of_nonneg_right k ns]
    exact exactLength.ge.trans (mul_le_mul_of_nonneg_left wide pm.le)
  · intro fit
    have choose (a : Seg L) := bin m pos a.val a.property.1 (a.property.2.trans fit)
    refine ⟨fun a => (choose a).choose,?_⟩
    intro a b eq
    have x := (choose a).choose_spec
    have y := (choose b).choose_spec
    change (choose a).choose = (choose b).choose at eq
    rw [eq] at x
    exact abs_le.mpr ⟨by linarith,by linarith⟩

def record (a0 W B eta y : ℝ) (p : Design) : Prop :=
  a0 ≤ p.1 ∧ p.1 ≤ a0+W ∧ |p.2| ≤ B ∧ |p.1-y| ≤ eta

def origin (a0 W B eta : ℝ) (a : Seg (W-2*eta)) : Design := (a0+a.val,-B)

theorem regular_record {a0 W B eta h : ℝ}
    (hh : 0 ≤ h ∧ h ≤ 10) (low : h ≤ a0-B) (high : a0+W+B ≤ 80-h) :
    ∀ y p, record a0 W B eta y p → regular h p := by
  rintro y p ⟨l,r,k,_⟩ u
  have bound : |p.2*u.val| ≤ B := by
    rw [abs_mul]
    exact (mul_le_of_le_one_right (abs_nonneg _) u.property).trans k
  obtain ⟨a,b⟩ := abs_le.mp bound
  unfold center
  exact ⟨hh.1,hh.2,by linarith,by linarith⟩

theorem clipped {a0 W B eta : ℝ} (noise : 2*eta ≤ W) :
    ∀ y, ∃ a, ∀ p, record a0 W B eta y p →
      Window (2*eta,2*B) (origin a0 W B eta a) p := by
  intro y
  let r := min (W-2*eta) (max 0 (y-eta-a0))
  have lo : 0 ≤ r := le_min (by linarith) (le_max_left _ _)
  have hi : r ≤ W-2*eta := min_le_left _ _
  refine ⟨⟨r,lo,hi⟩,?_⟩
  rintro p ⟨l,k,v,u⟩
  rw [abs_le] at u v
  have a : r ≤ p.1-a0 :=
    le_trans (min_le_right _ _) (max_le (by linarith) (by linarith))
  have b : p.1-a0-2*eta ≤ r :=
    le_min (by linarith) (le_trans (by linarith : p.1-a0-2*eta ≤ y-eta-a0) (le_max_right _ _))
  change a0+r ≤ p.1 ∧ p.1 ≤ a0+r+2*eta ∧ -B ≤ p.2 ∧ p.2 ≤ -B+2*B
  exact ⟨by linarith,by linarith,v.1,by linarith⟩

theorem realized (a0 W B eta : ℝ) :
    ∀ a, ∃ y, ∀ p, Window (2*eta,2*B) (origin a0 W B eta a) p →
      record a0 W B eta y p := by
  intro a
  refine ⟨a0+a.val+eta,?_⟩
  rintro p win
  change a0+a.val ≤ p.1 ∧ p.1 ≤ a0+a.val+2*eta ∧ -B ≤ p.2 ∧ p.2 ≤ -B+2*B at win
  obtain ⟨lo,hi⟩ := a.property
  unfold record
  rw [abs_le,abs_le]
  exact ⟨by linarith,by linarith,⟨by linarith,by linarith⟩,⟨by linarith,by linarith⟩⟩

theorem exact_budget {a0 W B eta h eps : ℝ} {m : ℕ}
    (hh : 0 ≤ h ∧ h ≤ 10) (low : h ≤ a0-B) (high : a0+W+B ≤ 80-h)
    (b : 0 ≤ B) (ne : 0 ≤ eta) (noise : 2*eta ≤ W) (pos : 0 < m) :
    Code (record a0 W B eta) (response h) m eps ↔
       h ≤ 2*eps ∨ W-2*eta ≤ m*(2*eps-(2*eta+2*B)) := by
  by_cases coarse : h ≤ 2*eps
  · refine iff_of_true ?_ (.inl coarse)
    rw [diameter]
    refine ⟨fun _ => ⟨0,pos⟩,?_⟩
    intro y z _ x w a v
    exact (task_metric (regular_record hh low high _ _ a)
      (regular_record hh low high _ _ v)).mpr ((min_le_left _ _).trans coarse)
  · rw [or_iff_right coarse,
      box_budget _ _ _ ⟨by dsimp;positivity,by dsimp;positivity⟩
        (regular_record hh low high) (clipped noise) (realized a0 W B eta) (not_le.mp coarse) m,
      ← line_budget (sub_nonneg.mpr noise) pos]
    simp only [d1,origin,add_sub_add_left_eq_sub,sub_self,abs_zero,add_zero]

end StaticShell
end

#print axioms StaticShell.bin
#print axioms StaticShell.line_budget
#print axioms StaticShell.regular_record
#print axioms StaticShell.clipped
#print axioms StaticShell.realized
#print axioms StaticShell.exact_budget
