import Fibers

/-! Round 7. Observation-space conditions for the sparse-fiber result.
We use the common physical units of two height readings. -/
set_option autoImplicit false
noncomputable section
open EditMemory Coupled GeometryBoundary Fibers
namespace TwoPieces
abbrev Point := Bool → ℝ

def Within (x z : Point) (r : ℝ) := ∀ i, |x i - z i| ≤ r
def Nonexp (F : Point → Point) : Prop :=
  ∀ x z r, Within x z r → Within (F x) (F z) r

def Single (F : Point → Point) : Prop :=
  ∀ x z, F x ≠ x → F z ≠ z → F x = F z → x = z

def point (a b : ℝ) : Point | false => a | true => b

def sorted (x : Point) : Point :=
  point (min (x false) (x true)) (max (x false) (x true))

def clipped (x : Point) : Point := point (min (x false) (x true)) (x true)

theorem min_le_max_abs {a b c d r : ℝ} (ha : |a-c| ≤ r) (hb : |b-d| ≤ r) :
    |min a b - min c d| ≤ r ∧ |max a b - max c d| ≤ r := by
  rw [abs_le] at ha hb
  rw [abs_le,abs_le]
  simp only [min_def,max_def]
  split_ifs <;> constructor <;> constructor <;> linarith

theorem sorted_nonexp : Nonexp sorted := by
  intro x z r h i
  have t := min_le_max_abs (h false) (h true)
  cases i
  · exact t.1
  · exact t.2

theorem clipped_nonexp : Nonexp clipped := by
  intro x z r h i
  cases i
  · exact (min_le_max_abs (h false) (h true)).1
  · exact h true

theorem sort_fixed (x : Point) : sorted x = x ↔ x false ≤ x true := by
  constructor
  · intro h
    have e : min (x false) (x true) = x false := congrFun h false
    exact min_eq_left_iff.mp e
  · intro h
    funext i
    cases i
    · exact min_eq_left h
    · exact max_eq_right h

theorem clip_fixed (x : Point) : clipped x = x ↔ x false ≤ x true := by
  constructor
  · intro h
    have e : min (x false) (x true) = x false := congrFun h false
    exact min_eq_left_iff.mp e
  · intro h
    funext i
    cases i
    · exact min_eq_left h
    · rfl

theorem sort_idem (x : Point) : sorted (sorted x) = sorted x :=
  (sort_fixed _).mpr ((min_le_left _ _).trans (le_max_left _ _))

theorem clip_idem (x : Point) : clipped (clipped x) = clipped x :=
  (clip_fixed _).mpr (min_le_right _ _)

theorem sort_single : Single sorted := by
  intro x z hx hz eq
  have lx := (lt_of_not_ge (mt (sort_fixed x).mpr hx)).le
  have lz := (lt_of_not_ge (mt (sort_fixed z).mpr hz)).le
  funext i
  cases i
  · have e : max (x false) (x true) = max (z false) (z true) := congrFun eq true
    rwa [max_eq_left lx,max_eq_left lz] at e
  · have e : min (x false) (x true) = min (z false) (z true) := congrFun eq false
    rwa [min_eq_right lx,min_eq_right lz] at e

theorem clip_image (x : Point) (h : clipped x ≠ x) :
    clipped x = point (x true) (x true) := by
  have e := (lt_of_not_ge (mt (clip_fixed x).mpr h)).le
  unfold clipped
  rw [min_eq_right e]

theorem clip_many : ¬Single clipped := by
  intro h
  have eq := h (point 2 0) (point 3 0)
    (by simp [clip_fixed,point]) (by simp [clip_fixed,point])
    (by norm_num [clipped,point])
  have bad : (2:ℝ) = 3 := congrFun eq false
  norm_num at bad

section Model
variable {V : Bool → Type} {Y : Type} (p : Problem Bool V Y Unit Bool)

def Realizes (F : Point → Point) : Prop :=
  ∀ b x, p.task b (p.edit b x ()) = F (p.task b x)

theorem contracting {F : Point → Point} (rep : Realizes p F) (ne : Nonexp F) :
    contract p p.task := by
  intro b x z r h
  rw [rep,rep]
  exact ne _ _ _ h

theorem task_inj {F : Point → Point} (rep : Realizes p F) (ne : Nonexp F)
    (sep : Separated p) (b : Bool) : Function.Injective (p.task b) := by
  intro x z eq
  by_contra diff
  obtain ⟨i,h⟩ := now sep (contracting p rep ne) b x z diff
  rw [eq,sub_self,abs_zero] at h
  exact (not_lt_of_ge (mul_nonneg (by norm_num) p.nonneg)) h

theorem sparse_of_single {F : Point → Point} (rep : Realizes p F) (ne : Nonexp F)
    (sep : Separated p) (one : Single F) : sparse p := by
  intro b x z hx hz e
  have inj := task_inj p rep ne sep b
  apply inj
  apply one
  · rw [← rep]; exact fun h => hx (inj h)
  · rw [← rep]; exact fun h => hz (inj h)
  · rw [← rep,← rep,e]

theorem sort_budget [∀ b, Fintype (V b)]
    (rep : Realizes p sorted) (tr : Trim p) (s : Separated p) (nf : noForced p) (n : ℕ) :
    Feasible p n ↔ ∃ D, bottom p D ∧ Fibers.Matching D ∧
      Fintype.card (V false) + Fintype.card (V true) ≤ n + weight p D := by
  have id : idem p := by
    intro b x
    apply task_inj p rep sorted_nonexp s b
    rw [rep,rep,sort_idem]
  exact weighted_budget p tr s id nf (sparse_of_single p rep sorted_nonexp s sort_single) n

end Model

/-- Two affine pieces meeting along t=0, when the negative half is fixed.
Coordinates here are tangent/normal coordinates, not the metric coordinates.
An exterior point has formula (s,t) -> (s + a*t,b*t).
This lemma gives the only possible signs of b under global idempotence. -/
def flatSide (a b : ℝ) (x : ℝ × ℝ) : ℝ × ℝ :=
  if x.2 ≤ 0 then x else (x.1 + a*x.2,b*x.2)

theorem normal_cases (a b : ℝ) (id : ∀ x, flatSide a b (flatSide a b x) = flatSide a b x) :
    (a = 0 ∧ b = 1) ∨ b = 0 ∨ b < 0 := by
  rcases lt_trichotomy b 0 with h|h|h
  · exact .inr (.inr h)
  · exact .inr (.inl h)
  · have v := id (0,1)
    norm_num [flatSide,not_le.mpr h] at v
    have one : b = 1 := by
      apply mul_left_cancel₀ h.ne'
      simpa using v.2
    subst b
    exact .inl ⟨by simpa using v.1,rfl⟩

theorem outside_injective (a b : ℝ) (h : b ≠ 0) (x z : ℝ × ℝ)
    (hx : flatSide a b x ≠ x) (hz : flatSide a b z ≠ z)
    (eq : flatSide a b x = flatSide a b z) : x = z := by
  have px : ¬x.2 ≤ 0 := fun le => hx (if_pos le)
  have pz : ¬z.2 ≤ 0 := fun le => hz (if_pos le)
  simp only [flatSide,if_neg px,if_neg pz,Prod.mk.injEq] at eq
  have e := mul_left_cancel₀ h eq.2
  exact Prod.ext (by linarith [eq.1,congrArg (fun t => a*t) e]) e

end TwoPieces
end
-- Audit below.
#print axioms TwoPieces.min_le_max_abs
#print axioms TwoPieces.sorted_nonexp
#print axioms TwoPieces.clipped_nonexp
#print axioms TwoPieces.sort_fixed
#print axioms TwoPieces.clip_fixed
#print axioms TwoPieces.sort_idem
#print axioms TwoPieces.clip_idem
#print axioms TwoPieces.sort_single
#print axioms TwoPieces.clip_image
#print axioms TwoPieces.clip_many
#print axioms TwoPieces.contracting
#print axioms TwoPieces.task_inj
#print axioms TwoPieces.sparse_of_single
#print axioms TwoPieces.sort_budget
#print axioms TwoPieces.normal_cases
#print axioms TwoPieces.outside_injective
