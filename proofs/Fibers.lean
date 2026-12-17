import GeometryBoundary

/-!
Round 7. Exact matching formulas for one idempotent edit.
Arbitrary query type, including simultaneous tolerance checks.
We charge all persistent states. The old layer_budget handles mixed pairs.
-/
set_option autoImplicit false
noncomputable section
open Finset EditMemory Coupled GeometryBoundary
open scoped Classical
namespace Fibers
variable {V : Bool → Type} {Y Q : Type} (p : Problem Bool V Y Unit Q)

def Matching (D : Finset (Pair V)) : Prop :=
  Set.InjOn Prod.fst (↑D : Set (Pair V)) ∧ Set.InjOn Prod.snd (↑D : Set (Pair V))

def upstairs (e : Pair V) : Prop :=
  safe p e ∧ p.edit false e.1 () ≠ e.1 ∧ p.edit true e.2 () ≠ e.2

def bonus (a : Pair V) : Prop :=
  ∃ e, upstairs p e ∧ step p () e = a

/-- Injectivity needed only on nonfixed states, separately in each branch. -/
def sparse : Prop :=
  ∀ b (x z : V b), p.edit b x () ≠ x → p.edit b z () ≠ z →
    p.edit b x () = p.edit b z () → x = z

def locked (T : Finset (Pair V)) := T.image (step p ())

def weight (D : Finset (Pair V)) := D.card + (D.filter (bonus p)).card

variable {D T F R : Finset (Pair V)}

theorem lock_subset (h : topMatch p D T) : locked p T ⊆ D := by
  intro e he
  obtain ⟨t,ht,rfl⟩ := mem_image.mp he
  exact (h.1 t ht).2.1

theorem lock_top (h : topMatch p D T) : topMatch p (locked p T) T := by
  refine ⟨?_,h.2⟩
  intro e he
  obtain ⟨s,_,l,r⟩ := h.1 e he
  exact ⟨s,mem_image_of_mem _ he,l,r⟩

theorem expand_top (h : topMatch p F T) (sub : F ⊆ D) : topMatch p D T := by
  refine ⟨?_,h.2⟩
  intro e he
  obtain ⟨s,l,a,b⟩ := h.1 e he
  exact ⟨s,sub l,a,b⟩

theorem lock_matching (sp : sparse p) (h : topMatch p D T) : Matching (locked p T) := by
  constructor
  · intro a ha b hb eq
    obtain ⟨e,he,rfl⟩ := mem_image.mp ha
    obtain ⟨f,hf,rfl⟩ := mem_image.mp hb
    have left := sp false e.1 f.1 (h.1 _ he).2.2.1 (h.1 _ hf).2.2.1 eq
    exact congrArg (step p ()) (h.2.1 he hf left)
  · intro a ha b hb eq
    obtain ⟨e,he,rfl⟩ := mem_image.mp ha
    obtain ⟨f,hf,rfl⟩ := mem_image.mp hb
    have right := sp true e.2 f.2 (h.1 _ he).2.2.2 (h.1 _ hf).2.2.2 eq
    exact congrArg (step p ()) (h.2.2 he hf right)

theorem lock_size (sp : sparse p) (h : topMatch p D T) : (locked p T).card = T.card := by
  apply card_image_of_injOn
  intro e he f hf eq
  exact h.2.1 he hf (sp false _ _ (h.1 _ he).2.2.1 (h.1 _ hf).2.2.1
    (congrArg Prod.fst eq))

theorem locked_paid (h : topMatch p D T) (sub : locked p T ⊆ F) :
    locked p T ⊆ F.filter (bonus p) := by
  intro a ha
  refine mem_filter.mpr ⟨sub ha,?_⟩
  obtain ⟨e,he,rfl⟩ := mem_image.mp ha
  exact ⟨e,⟨(h.1 _ he).1,(h.1 _ he).2.2⟩,rfl⟩

/-- Witnesses of distinct matched bottom edges cannot fight for a top endpoint.
No uniqueness of preimages is needed in this direction. -/
theorem lift_matching (m : Matching D) :
    ∃ T, topMatch p D T ∧ T.card = (D.filter (bonus p)).card := by
  let B := D.filter (bonus p)
  have existsUp (e : B) := (mem_filter.mp e.property).2
  let f (e : B) := (existsUp e).choose
  have spec (e : B) : upstairs p (f e) ∧ step p () (f e) = e.val :=
    (existsUp e).choose_spec
  have old (e : B) : e.val ∈ D := (mem_filter.mp e.property).1
  have inj : Function.Injective f := by
    intro i j eq
    exact Subtype.ext ((spec i).2.symm.trans ((congrArg (step p ()) eq).trans (spec j).2))
  refine ⟨univ.image f,⟨?_,?_,?_⟩,?_⟩
  · intro e he
    obtain ⟨i,_,rfl⟩ := mem_image.mp he
    exact ⟨(spec i).1.1,(spec i).2.symm ▸ old i,(spec i).1.2⟩
  · intro e he z hz eq
    obtain ⟨i,_,rfl⟩ := mem_image.mp he
    obtain ⟨j,_,rfl⟩ := mem_image.mp hz
    have g : i.val.1 = j.val.1 := by
      rw [← (spec i).2,← (spec j).2]
      exact congrArg (fun v => p.edit false v ()) eq
    exact congrArg f (Subtype.ext (m.1 (old i) (old j) g))
  · intro e he z hz eq
    obtain ⟨i,_,rfl⟩ := mem_image.mp he
    obtain ⟨j,_,rfl⟩ := mem_image.mp hz
    have g : i.val.2 = j.val.2 := by
      rw [← (spec i).2,← (spec j).2]
      exact congrArg (fun v => p.edit true v ()) eq
    exact congrArg f (Subtype.ext (m.2 (old i) (old j) g))
  · rw [card_image_of_injective _ inj,card_univ,Fintype.card_coe]

theorem union_match (mf : Matching F) (mr : Matching R) (a : Apart R F) :
    Matching (F ∪ R) := by
  constructor
  · intro e he z hz eq
    rcases mem_union.mp he with h|h <;> rcases mem_union.mp hz with k|k
    · exact mf.1 h k eq
    · exact ((a _ k _ h).1 eq.symm).elim
    · exact ((a _ h _ k).1 eq).elim
    · exact mr.1 h k eq
  · intro e he z hz eq
    rcases mem_union.mp he with h|h <;> rcases mem_union.mp hz with k|k
    · exact mf.2 h k eq
    · exact ((a _ k _ h).2 eq.symm).elim
    · exact ((a _ h _ k).2 eq).elim
    · exact mr.2 h k eq

theorem gain_match (m : Matching R) : gain R = (R.card : ℤ) := by
  unfold gain
  rw [card_image_of_injOn m.1,card_image_of_injOn m.2]
  omega

variable [∀ b, Fintype (V b)]

theorem erase_free {e f : Pair V} (hf : f ∈ D) (ne : f ≠ e)
    (same : e.1 = f.1 ∨ e.2 = f.2) :
    price (D.erase e) ≤ price D := by
  have keep : f ∈ D.erase e := mem_erase.mpr ⟨ne,hf⟩
  apply no_extra (erase_subset _ _)
  rcases same with l|r
  · left
    intro x hx
    apply (left_iff _ _).mpr
    rintro ⟨y,hy⟩
    apply (left_iff _ _).mp hx
    by_cases eq : (x,y) = e
    · have g : x = f.1 := (congrArg Prod.fst eq).trans l
      exact ⟨_,by rw [g]; exact keep⟩
    · exact ⟨y,mem_erase.mpr ⟨eq,hy⟩⟩
  · right
    intro y hy
    apply (right_iff _ _).mpr
    rintro ⟨x,hx⟩
    apply (right_iff _ _).mp hy
    by_cases eq : (x,y) = e
    · have g : y = f.2 := (congrArg Prod.snd eq).trans r
      exact ⟨_,by rw [g]; exact keep⟩
    · exact ⟨x,mem_erase.mpr ⟨eq,hx⟩⟩

/-- The prescribed subset F may itself have shared endpoints. -/
theorem clean (sub : F ⊆ D) :
    ∃ R, F ∪ R ⊆ D ∧ Matching R ∧ Apart R F ∧ price (F ∪ R) ≤ price D := by
  let pool := D.powerset.filter (fun E => F ⊆ E ∧ price E ≤ price D)
  have witness : D ∈ pool := mem_filter.mpr ⟨mem_powerset.mpr (Subset.refl _),sub,le_rfl⟩
  obtain ⟨E,he,best⟩ := exists_min_image pool Finset.card ⟨D,witness⟩
  obtain ⟨subD,subF,cost⟩ := mem_filter.mp he
  have unique (e : Pair V) (h : e ∈ E \ F) (f : Pair V) (k : f ∈ E)
      (same : e.1 = f.1 ∨ e.2 = f.2) : e = f := by
    by_contra ne
    obtain ⟨hin,hout⟩ := mem_sdiff.mp h
    have stays : F ⊆ E.erase e := fun x hx =>
      mem_erase.mpr ⟨fun eq => hout (eq ▸ hx),subF hx⟩
    have small := (erase_free k (Ne.symm ne) same).trans cost
    have smaller : E.erase e ∈ pool := mem_filter.mpr
      ⟨mem_powerset.mpr ((erase_subset _ _).trans (mem_powerset.mp subD)),stays,small⟩
    exact (not_le.mpr (card_erase_lt_of_mem hin)) (best _ smaller)
  have eq : F ∪ (E \ F) = E := by
    ext i
    simp only [mem_union,mem_sdiff]
    have := @subF i
    tauto
  refine ⟨E \ F, by rw [eq]; exact mem_powerset.mp subD, ⟨?_,?_⟩,?_,by rw [eq]; exact cost⟩
  · exact fun i hi j hj g => unique i hi j (mem_sdiff.mp hj).1 (.inl g)
  · exact fun i hi j hj g => unique i hi j (mem_sdiff.mp hj).1 (.inr g)
  · intro i hi j hj
    have ne : i ≠ j := fun e => (mem_sdiff.mp hi).2 (e ▸ hj)
    exact ⟨fun g => ne (unique i hi j (subF hj) (.inl g)),
           fun g => ne (unique i hi j (subF hj) (.inr g))⟩

-- Formulas below.

/-- Exact interface with the entire residual matching, without sparsity.
R can match a free boundary vertex to an interior vertex. -/
theorem residual_budget (tr : Trim p) (sep : Separated p) (id : idem p)
    (s : noForced p) (n : ℕ) :
    Feasible p n ↔ ∃ T R, bottom p (locked p T) ∧ topMatch p (locked p T) T ∧
      bottom p R ∧ Matching R ∧ Apart R (locked p T) ∧
      price (locked p T) ≤ n + T.card + R.card := by
  rw [layer_budget p tr sep id s]
  constructor
  · rintro ⟨D,T,bot,tm,cost⟩
    have sub := lock_subset p tm
    obtain ⟨R,inc,m,a,c⟩ := clean sub
    have eq := gain_add a
    rw [gain_match m,union_comm] at eq
    have u := gain_price (locked p T ∪ R)
    have v := gain_price (locked p T)
    refine ⟨T,R,fun e h => bot e (sub h),lock_top p tm,
      fun e h => bot e (inc (mem_union_right _ h)),m,a,?_⟩
    omega
  · rintro ⟨T,R,h,tm,g,m,a,cost⟩
    refine ⟨locked p T ∪ R,T,?_,expand_top p tm subset_union_left,?_⟩
    · intro e he
      exact (mem_union.mp he).elim (h e) (g e)
    · have eq := gain_add a
      rw [gain_match m,union_comm] at eq
      have u := gain_price (locked p T ∪ R)
      have v := gain_price (locked p T)
      omega

/-- Exact threshold formulation of the proposed maximum weight matching.
Each chosen edge counts once, plus once if it has a jointly safe upstream lift. -/
theorem weighted_budget (tr : Trim p) (sep : Separated p) (id : idem p)
    (s : noForced p) (sp : sparse p) (n : ℕ) :
    Feasible p n ↔ ∃ D, bottom p D ∧ Matching D ∧
      Fintype.card (V false) + Fintype.card (V true) ≤ n + weight p D := by
  rw [layer_budget p tr sep id s]
  constructor
  · rintro ⟨D,T,bot,tm,cost⟩
    obtain ⟨R,inc,m,a,c⟩ := clean (lock_subset p tm)
    have mm := union_match (lock_matching p sp tm) m a
    have g := gain_price (locked p T ∪ R)
    rw [gain_match mm] at g
    have paid := card_le_card (locked_paid p tm (F:=locked p T ∪ R) subset_union_left)
    rw [lock_size p sp tm] at paid
    refine ⟨_,fun e h => bot e (inc h),mm,?_⟩
    unfold weight
    omega
  · rintro ⟨D,b,m,c⟩
    obtain ⟨T,tm,e⟩ := lift_matching p m
    refine ⟨D,T,b,tm,?_⟩
    have g := gain_price D
    rw [gain_match m] at g
    unfold weight at c
    omega

section Coordinates
variable {I : Type}
def contract (x : ∀ b, V b → I → ℝ) : Prop :=
  ∀ b a c (r : ℝ), (∀ i, |x b a i - x b c i| ≤ r) →
    ∀ i, |x b (p.edit b a ()) i - x b (p.edit b c ()) i| ≤ r

omit [∀ b, Fintype (V b)] in
theorem now {p : Problem Bool V Y Unit I} (sep : Separated p) (ne : contract p p.task)
    (b : Bool) (x z : V b) (h : x ≠ z) :
    ∃ q, 2*p.tol < |p.task b x q - p.task b z q| := by
  by_contra none
  have old (i) : |p.task b x i - p.task b z i| ≤ 2*p.tol :=
    le_of_not_gt (fun k => none ⟨i,k⟩)
  obtain ⟨w,q,bad⟩ := sep b x z h
  have all (t : List Unit) (u v : V b)
      (le : ∀ i, |p.task b u i - p.task b v i| ≤ 2*p.tol) :
      ∀ i, |p.task b (t.foldl (p.edit b) u) i -
            p.task b (t.foldl (p.edit b) v) i| ≤ 2*p.tol := by
    induction t generalizing u v with
    | nil => exact le
    | cons a t ih =>
      cases a
      exact ih _ _ (ne b u v _ le)
  exact not_lt_of_ge (all w x z old q) bad

end Coordinates

end Fibers
end
-- Audit below.
#print axioms Fibers.lock_subset
#print axioms Fibers.lock_top
#print axioms Fibers.expand_top
#print axioms Fibers.lock_matching
#print axioms Fibers.lock_size
#print axioms Fibers.locked_paid
#print axioms Fibers.lift_matching
#print axioms Fibers.union_match
#print axioms Fibers.gain_match
#print axioms Fibers.erase_free
#print axioms Fibers.clean
#print axioms Fibers.residual_budget
#print axioms Fibers.weighted_budget
#print axioms Fibers.now
