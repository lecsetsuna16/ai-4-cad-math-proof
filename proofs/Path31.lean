import Glued30
import Even31

namespace Path31
open Even31
noncomputable section
set_option autoImplicit false
variable {Q : Type}
abbrev History (Q : Type) := List (Q × ℤ)
abbrev Strategy (Q : Type) := History Q → Sum Bool Q

/-- Finite derivations only. The strategy itself is any function on unbounded histories. -/
inductive Run (π : Strategy Q) (readout : Q → ℤ) :
    History Q → List Q → Bool → Prop where
  | halt {h b} : π h = .inl b → Run π readout h [] b
  | ask {h q qs b} : π h = .inr q → Run π readout ((q, readout q)::h) qs b →
      Run π readout h (q::qs) b

theorem deterministic {π : Strategy Q} {ans : Q → ℤ} {h : History Q} {qs : List Q} {d : Bool}
    (run : Run π ans h qs d) :
    ∀ {ks e}, Run π ans h ks e → qs = ks ∧ d = e := by
  induction run with
  | halt eq =>
    intro ks e other
    cases other with
    | halt r => exact ⟨rfl, Sum.inl.inj (eq.symm.trans r)⟩
    | ask r _ => cases eq.symm.trans r
  | ask eq _ ih =>
    intro ks e other
    cases other with
    | halt r => cases eq.symm.trans r
    | ask r sub =>
      have z := Sum.inr.inj (eq.symm.trans r)
      cases z
      obtain ⟨s,t⟩ := ih sub
      exact ⟨by rw [s],t⟩

theorem replay {π : Strategy Q} {a b : Q → ℤ} {h : History Q} {qs : List Q} {d : Bool}
    (run : Run π a h qs d) (same : ∀ q ∈ qs, b q = a q) :
    Run π b h qs d := by
  induction run with
  | halt eq => exact .halt eq
  | @ask h q qs d eq _ ih =>
    apply Run.ask eq
    rw [same q (by simp)]
    exact ih (fun k hk => same k (by simp [hk]))

def Band (a b x : ℝ) := a ≤ x ∧ x ≤ b
def Truth (t x : ℝ) : Bool := if x ≤ t then true else false
def Solves (A : ℝ → Q → ℤ) (a b t : ℝ) :=
  ∃ π : Strategy Q, ∀ x, Band a b x → ∃ qs, Run π (A x) [] qs (Truth t x)
def One (A : ℝ → Q → ℤ) (a b t : ℝ) :=
  ∃ (q : Q) (g : ℤ → Bool), ∀ x, Band a b x → g (A x q) = Truth t x

theorem one_solves {A : ℝ → Q → ℤ} {a b t : ℝ} (h : One A a b t) : Solves A a b t := by
  obtain ⟨q,g,ok⟩ := h
  refine ⟨fun hist => match hist with
    | [] => .inr q
    | (_,z)::_ => .inl (g z), ?_⟩
  intro x hx
  refine ⟨[q],Run.ask rfl (Run.halt ?_)⟩
  exact congrArg Sum.inl (ok x hx)

def RightFlat (A : ℝ → Q → ℤ) (t : ℝ) (q : Q) :=
  ∃ r, t < r ∧ ∀ x, t < x → x < r → A x q = A t q

theorem obstruction {A : ℝ → Q → ℤ} {a b t : ℝ} (lo : a ≤ t) (hi : t < b)
    (flat : ∀ q, RightFlat A t q) : ¬ Solves A a b t := by
  rintro ⟨π,good⟩
  obtain ⟨qs,run⟩ := good t ⟨lo,hi.le⟩
  obtain ⟨r,hr,inside⟩ := Glued30.prefix_right A t flat qs
  obtain ⟨x,l,u⟩ := exists_between (lt_min hr hi)
  have xb := lt_of_lt_of_le u (min_le_right r b)
  have replayed := replay run (inside x l (lt_of_lt_of_le u (min_le_left r b)))
  obtain ⟨ks,other⟩ := good x ⟨lo.trans l.le,xb.le⟩
  have e := (deterministic replayed other).2
  simp [Truth,not_le.mpr l] at e

/-- No continuity assumption on the codes. Only monotonicity on the source interval. -/
def Sep (A : ℝ → Q → ℤ) (t b : ℝ) :=
  ∃ q, ∀ x, t < x → x ≤ b → A t q < A x q

theorem ordered_test {A : ℝ → Q → ℤ} {a b t : ℝ} (lo : a ≤ t) (hi : t < b)
    (inc : ∀ q x y, Band a b x → Band a b y → x ≤ y → A x q ≤ A y q) :
    (Solves A a b t ↔ Sep A t b) ∧ (Sep A t b ↔ One A a b t) := by
  have ht : Band a b t := ⟨lo,hi.le⟩
  have s : Solves A a b t → Sep A t b := by
    intro can
    by_contra! no
    apply obstruction lo hi _ can
    intro q
    unfold Sep at no
    push_neg at no
    obtain ⟨v,hv,vu,le⟩ := no q
    refine ⟨v,hv,?_⟩
    intro x l r
    have hx : Band a b x := ⟨lo.trans l.le,r.le.trans vu⟩
    exact le_antisymm ((inc q x v hx ⟨lo.trans hv.le,vu⟩ r.le).trans le)
      (inc q t x ht hx l.le)
  have u : Sep A t b → One A a b t := by
    rintro ⟨q,c⟩
    refine ⟨q,fun k => if k ≤ A t q then true else false,?_⟩
    intro x hx
    by_cases l : x ≤ t
    · simp [Truth,l,inc q x t hx ht l]
    · simp [Truth,l,not_le.mpr (c x (lt_of_not_ge l) hx.2)]
  exact ⟨⟨s,fun h => one_solves (u h)⟩,⟨u,fun h => s (one_solves h)⟩⟩

/-- Explicit epsilon-delta continuity at the interior threshold, relative to the interval. -/
def Cont (f : ℝ → ℝ) (a b t : ℝ) :=
  ∀ ε : ℝ, 0 < ε → ∃ δ : ℝ, 0 < δ ∧
    ∀ x, Band a b x → |x-t| < δ → |f x-f t| < ε
def Active (f : ℝ → ℝ) (a b : ℝ) :=
  ∀ x y, Band a b x → Band a b y → x < y → f x < f y
def Flat (f : ℝ → ℝ) (a b : ℝ) :=
  ∀ x y, Band a b x → Band a b y → f x = f y

theorem right_local {f : ℝ → ℝ} {a b t : ℝ} (lo : a ≤ t) (hi : t < b)
    (c : Cont f a b t) (inc : Active f a b) (h : ¬ LowTie (f t)) :
    ∃ r, t < r ∧ ∀ x, t < x → x < r → rnd (f x) = rnd (f t) := by
  have slack := no_right_edge h
  obtain ⟨d,hd,L⟩ := c _ (sub_pos.mpr slack)
  refine ⟨min (t+d) b,lt_min (by linarith) hi,?_⟩
  intro x l r
  have hx : Band a b x := ⟨lo.trans l.le,(lt_of_lt_of_le r (min_le_right _ _)).le⟩
  have xd := lt_of_lt_of_le r (min_le_left _ _)
  have small := (abs_lt.mp (L x hx (by rw [abs_of_pos (sub_pos.mpr l)]; linarith))).2
  have grow := inc t x ⟨lo,hi.le⟩ hx l
  apply eval_cell
  left
  constructor <;> linarith [(edges (in_cell (f t))).1]

theorem left_local {f : ℝ → ℝ} {a b t : ℝ} (lo : a < t) (hi : t ≤ b)
    (c : Cont f a b t) (inc : Active f a b) :
    ∃ r, r < t ∧ ∀ x, r < x → x < t →
      rnd (f x) = if f t = (rnd (f t):ℝ)-1/2 then rnd (f t)-1 else rnd (f t) := by
  have bd := edges (in_cell (f t))
  by_cases eq : f t = (rnd (f t):ℝ)-1/2
  · obtain ⟨d,hd,L⟩ := c 1 (by norm_num)
    refine ⟨max (t-d) a,max_lt (by linarith) lo,?_⟩
    intro x l r
    have hx : Band a b x := ⟨(lt_of_le_of_lt (le_max_right _ _) l).le,r.le.trans hi⟩
    have xd := lt_of_le_of_lt (le_max_left _ _) l
    have small := (abs_lt.mp (L x hx (by rw [abs_of_neg (sub_neg.mpr r)]; linarith))).1
    have grow := inc x t hx ⟨lo.le,hi⟩ r
    rw [if_pos eq]
    apply eval_cell
    left
    push_cast
    constructor <;> linarith
  · have slack := lt_of_le_of_ne bd.1 (Ne.symm eq)
    obtain ⟨d,hd,L⟩ := c _ (sub_pos.mpr slack)
    refine ⟨max (t-d) a,max_lt (by linarith) lo,?_⟩
    intro x l r
    have hx : Band a b x := ⟨(lt_of_le_of_lt (le_max_right _ _) l).le,r.le.trans hi⟩
    have xd := lt_of_le_of_lt (le_max_left _ _) l
    have small := (abs_lt.mp (L x hx (by rw [abs_of_neg (sub_neg.mpr r)]; linarith))).1
    have grow := inc x t hx ⟨lo.le,hi⟩ r
    rw [if_neg eq]
    apply eval_cell
    left
    constructor <;> linarith

theorem constant_both {f : ℝ → ℝ} {a b t : ℝ} (ht : Band a b t)
    (k : Flat f a b) (x : ℝ) (hx : Band a b x) : rnd (f x) = rnd (f t) :=
  congrArg rnd (k x t hx ht)

def coded (f : Q → ℝ → ℝ) (x : ℝ) (q : Q) := rnd (f q x)
def Hit (f : Q → ℝ → ℝ) (a b t : ℝ) :=
  ∃ q, Active (f q) a b ∧ ∃ j : ℤ, j%4=1 ∧ f q t = (j:ℝ)/2

/-- Corrected R30 Proposition 3, including unbounded-depth strategies. -/
theorem proposition3 {f : Q → ℝ → ℝ} {a b t : ℝ} (lo : a < t) (hi : t < b)
    (model : ∀ q, (Active (f q) a b ∧ Cont (f q) a b t) ∨ Flat (f q) a b) :
    (Solves (coded f) a b t ↔ Hit f a b t) ∧
    (Hit f a b t ↔ One (coded f) a b t) := by
  have ht : Band a b t := ⟨lo.le,hi.le⟩
  have necessary : Solves (coded f) a b t → Hit f a b t := by
    intro sol
    by_contra no
    apply obstruction lo.le hi _ sol
    intro q
    rcases model q with ⟨inc,c⟩|k
    · apply right_local lo.le hi c inc
      intro eq
      exact no ⟨q,inc,(residue _).mp eq⟩
    · exact ⟨b,hi,fun x l r => constant_both ht k x ⟨lo.le.trans l.le,r.le⟩⟩
  have sufficient : Hit f a b t → One (coded f) a b t := by
    rintro ⟨q,inc,j,p,e⟩
    refine ⟨q,fun r => if r ≤ rnd (f q t) then true else false,?_⟩
    intro x hx
    have z := (residue _).mpr ⟨j,p,e⟩
    rcases lt_trichotomy x t with h|h|h
    · simp [coded,Truth,h.le,mono (inc x t hx ht h).le]
    · subst x; simp [coded,Truth]
    · simp [coded,Truth,not_le.mpr h,not_le.mpr (edge_jump z (inc t x ht hx h))]
  exact ⟨⟨necessary,fun h => one_solves (sufficient h)⟩,
    ⟨sufficient,fun h => necessary (one_solves h)⟩⟩

end
end Path31

#print axioms Path31.deterministic
#print axioms Path31.replay
#print axioms Path31.one_solves
#print axioms Path31.obstruction
#print axioms Path31.ordered_test
#print axioms Path31.right_local
#print axioms Path31.left_local
#print axioms Path31.constant_both
#print axioms Path31.proposition3
