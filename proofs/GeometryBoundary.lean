import OneEdit

/-!
One idempotent command. Any optimal price can be attained by a set of
fixed edges and a matching of upstream edges enabled by them. No ambiguous starts.
Two representation lemmas: componentwise linear interpolation retains all
threshold comparisons, and a single ordered reading forbids a branching star
of fixed points. All task comparisons use closed error intervals.
-/
set_option autoImplicit false
noncomputable section
open Finset EditMemory Coupled
open scoped Classical
namespace GeometryBoundary

section Layers
variable {V : Bool → Type} {Y Q : Type} (p : Problem Bool V Y Unit Q)

def idem : Prop := ∀ b v, p.edit b (p.edit b v ()) () = p.edit b v ()
def noForced : Prop := ∀ y, false ∈ p.possible y → true ∈ p.possible y → False

def fixed (e : Pair V) : Prop := step p () e = e
def bottom (D : Finset (Pair V)) : Prop := ∀ e ∈ D, fixed p e ∧ safe p e

/-- Both endpoints are strictly upstream, with no endpoint shared by two pairs. -/
def topMatch (D T : Finset (Pair V)) : Prop :=
  (∀ e ∈ T, safe p e ∧ step p () e ∈ D ∧
    p.edit false e.1 () ≠ e.1 ∧ p.edit true e.2 () ≠ e.2) ∧
  Set.InjOn Prod.fst (↑T : Set (Pair V)) ∧ Set.InjOn Prod.snd (↑T : Set (Pair V))

theorem lands (h : idem p) (e : Pair V) : fixed p (step p () e) :=
  Prod.ext (h false e.1) (h true e.2)

variable {P D T : Finset (Pair V)}

theorem assembled (s : noForced p) (d : bottom p D) (t : topMatch p D T) :
    Good p (D ∪ T) := by
  refine ⟨fun y l r => (s y l r).elim,?_,?_⟩
  · intro e he
    rcases mem_union.mp he with h|h
    · exact (d _ h).2
    · exact (t.1 _ h).1
  · intro e he u
    cases u
    apply mem_union.mpr
    left
    rcases mem_union.mp he with h|h
    · rw [show step p () e = e from (d e h).1]
      exact h
    · exact (t.1 e h).2.1

theorem distinct_layers (d : bottom p D) (t : topMatch p D T) : Apart T D := by
  intro e he f hf
  have z : step p () f = f := (d _ hf).1
  obtain ⟨_,_,h,k⟩ := t.1 _ he
  constructor
  · intro eq
    apply h
    rw [eq]
    exact congrArg Prod.fst z
  · intro eq
    apply k
    rw [eq]
    exact congrArg Prod.snd z

theorem unit_gain (t : topMatch p D T) : gain T = (T.card : ℤ) := by
  unfold gain
  rw [card_image_of_injOn t.2.1,card_image_of_injOn t.2.2]
  omega

variable [∀ b, Fintype (V b)]

theorem saving (d : bottom p D) (t : topMatch p D T) :
    price (D ∪ T) + T.card = price D := by
  have a := gain_price (D ∪ T)
  have b := gain_price D
  have c := gain_add (distinct_layers p d t)
  rw [union_comm] at c
  rw [c,unit_gain p t] at a
  omega

theorem exclusive (id : idem p) (s : noForced p) (ok : Good p P)
    (thin : Thin p P) {e f : Pair V} (he : e ∈ P) (up : ¬fixed p e)
    (hf : f ∈ P) (share : e.1 = f.1 ∨ e.2 = f.2) : e = f := by
  by_contra ne
  have sub := erase_subset e P
  have ok' : Good p (P.erase e) := by
    refine ⟨fun y l r => (s _ l r).elim,fun a h => ok.2.1 a (sub h),?_⟩
    intro a ha u
    cases u
    exact mem_erase.mpr ⟨fun eq => up (eq ▸ lands p id a),ok.2.2 a (sub ha) ()⟩
  have hf' : f ∈ P.erase e := mem_erase.mpr ⟨Ne.symm ne,hf⟩
  have keep : left (P.erase e) ⊆ left P ∨ right (P.erase e) ⊆ right P := by
    rcases share with l|r
    · left
      intro x hx
      apply (left_iff _ _).mpr
      rintro ⟨z,hz⟩
      apply (left_iff _ _).mp hx
      by_cases q : (x,z) = e
      · have a : x = f.1 := (congrArg Prod.fst q).trans l
        exact ⟨f.2,by rw [a]; exact hf'⟩
      · exact ⟨z,mem_erase.mpr ⟨q,hz⟩⟩
    · right
      intro z hz
      apply (right_iff _ _).mpr
      rintro ⟨x,hx⟩
      apply (right_iff _ _).mp hz
      by_cases q : (x,z) = e
      · have a : z = f.2 := (congrArg Prod.snd q).trans r
        exact ⟨f.1,by rw [a]; exact hf'⟩
      · exact ⟨x,mem_erase.mpr ⟨q,hx⟩⟩
  exact (not_le.mpr (card_erase_lt_of_mem he)) (thin _ ok' (no_extra sub keep))

theorem split_layers (id : idem p) (s : noForced p) (ok : Good p P) (thin : Thin p P) :
    ∃ D T, bottom p D ∧ topMatch p D T ∧ D ∪ T = P := by
  let D := P.filter (fixed p)
  let T := P.filter (fun e => ¬fixed p e)
  refine ⟨D,T,?_,⟨?_,?_,?_⟩,?_⟩
  · intro e h
    exact ⟨(mem_filter.mp h).2,ok.2.1 _ (mem_filter.mp h).1⟩
  · intro e h
    obtain ⟨he,up⟩ := mem_filter.mp h
    have nxt := ok.2.2 e he ()
    refine ⟨ok.2.1 _ he,mem_filter.mpr ⟨nxt,lands p id e⟩,?_,?_⟩
    · intro eq
      exact up (exclusive p id s ok thin he up nxt (.inl eq.symm)).symm
    · intro eq
      exact up (exclusive p id s ok thin he up nxt (.inr eq.symm)).symm
  · intro e he f hf eq
    exact exclusive p id s ok thin (mem_filter.mp he).1 (mem_filter.mp he).2
      (mem_filter.mp hf).1 (.inl eq)
  · intro e he f hf eq
    exact exclusive p id s ok thin (mem_filter.mp he).1 (mem_filter.mp he).2
      (mem_filter.mp hf).1 (.inr eq)
  · ext e
    simp [D,T,← and_or_left]
    exact fun _ => Classical.em _

theorem layer_budget (tr : Trim p) (sep : Separated p) (id : idem p)
    (s : noForced p) (n : ℕ) :
    Feasible p n ↔ ∃ D T, bottom p D ∧ topMatch p D T ∧ price D ≤ n + T.card := by
  rw [pair_budget p tr sep n]
  constructor
  · rintro ⟨P,ok,h⟩
    obtain ⟨S,gs,thin,le⟩ := trim_pairs p ok
    obtain ⟨D,T,d,t,rfl⟩ := split_layers p id s gs thin
    have eq := saving p d t
    exact ⟨D,T,d,t,by omega⟩
  · rintro ⟨D,T,d,t,h⟩
    have eq := saving p d t
    exact ⟨D ∪ T,assembled p s d t, by omega⟩

end Layers
-- Geometry below.

section Slab

abbrev UnitI := {t : ℝ // 0 ≤ t ∧ t ≤ 1}
def front : UnitI := ⟨0,by norm_num⟩
def back : UnitI := ⟨1,by norm_num⟩
def blend (t : UnitI) (a b : ℝ) := (1-t.val)*a + t.val*b

theorem blend_bound (t : UnitI) {a b c d k : ℝ}
    (l : |a-c| ≤ k) (r : |b-d| ≤ k) :
    |blend t a b - blend t c d| ≤ k := by
  have pos := t.property.1
  have sub := sub_nonneg.mpr t.property.2
  obtain ⟨la,lb⟩ := abs_le.mp l
  obtain ⟨ra,rb⟩ := abs_le.mp r
  unfold blend
  rw [abs_le]
  constructor
  · linarith only [mul_le_mul_of_nonneg_left la sub,mul_le_mul_of_nonneg_left ra pos]
  · linarith only [mul_le_mul_of_nonneg_left lb sub,mul_le_mul_of_nonneg_left rb pos]

/-- Each spatial query uses two consecutive control values and a barycentric
coordinate. We need only the endpoint property, so this also covers repeated knots
with the chosen convention. The actual interval is described in the report. -/
structure Grid (Q W : Type) where
  l : W → Q
  r : W → Q
  t : W → UnitI
  node : ∀ q, ∃ x, l x = q ∧ t x = front

variable {V : Bool → Type} {Y Q W : Type} (p : Problem Bool V Y Unit Q) (g : Grid Q W)

def line (b : Bool) (v : V b) (x : W) :=
  blend (g.t x) (p.task b v (g.l x)) (p.task b v (g.r x))

def height (b : Bool) (v : V b) (q : W × UnitI) : ℝ :=
  10 + blend q.2 (line p g b v q.1) (line p g b (p.edit b v ()) q.1)

def surface : Problem Bool V Y Unit (W × UnitI) :=
  ⟨p.possible,p.initial,p.edit,height p g,p.tol,p.nonneg⟩

def extrude (h : W × UnitI → ℝ) : W × UnitI → ℝ :=
  fun q => h (q.1,back)

theorem extrusion_idem (h : W × UnitI → ℝ) :
    extrude (extrude h) = extrude h := rfl

theorem commutes (id : idem p) (b : Bool) (v : V b) :
    extrude (height p g b v) = height p g b (p.edit b v ()) := by
  funext q
  simp [extrude,height,blend,back,id b v]
  ring

theorem hits (q : Q) :
    ∃ x, ∀ b v, height p g b v (x,front) = 10 + p.task b v q := by
  obtain ⟨x,hx,ht⟩ := g.node q
  exact ⟨x,fun b v => by simp [height,line,blend,hx,ht,front]⟩

theorem sep_lift (s : Separated p) : Separated (surface p g) := by
  intro b v z ne
  obtain ⟨w,q,h⟩ := s b v z ne
  obtain ⟨x,hx⟩ := hits p g q
  refine ⟨w,(x,front),?_⟩
  simp only [surface,hx,add_sub_add_left_eq_sub]
  exact h

theorem line_safe {a : V false} {b : V true} (h : safe p (a,b)) (x : W) :
    |line p g false a x - line p g true b x| ≤ 2*p.tol :=
  blend_bound _ (h (g.l x)) (h (g.r x))

theorem surface_safe (stable : ∀ e, safe p e → safe p (step p () e))
    (e : Pair V) : safe (surface p g) e ↔ safe p e := by
  constructor
  · intro h q
    obtain ⟨x,hx⟩ := hits p g q
    have v := h (x,front)
    simpa only [surface,hx,add_sub_add_left_eq_sub] using v
  · intro h q
    simp only [surface,height,add_sub_add_left_eq_sub]
    exact blend_bound q.2 (line_safe p g h q.1) (line_safe p g (stable e h) q.1)

theorem surface_budget [∀ b, Fintype (V b)] (tr : Trim p) (s : Separated p)
    (stable : ∀ e, safe p e → safe p (step p () e)) (n : ℕ) :
    Feasible (surface p g) n ↔ Feasible p n := by
  have tr' : Trim (surface p g) := tr
  rw [pair_budget _ tr' (sep_lift p g s),pair_budget _ tr s]
  simp only [Good,surface_safe p g stable]
  rfl

theorem geometry_decision {E I J : Type} [Fintype E] [Fintype I] [Fintype J]
    (el : I → E) (tag : I → J) (all : Function.Surjective el)
    (grid : Grid (OneEdit.Query E I J) W) (k : ℕ) :
    Feasible (surface (OneEdit.instanceOf el tag) grid) (OneEdit.offset I J + k) ↔
      ∃ S : Finset J, OneEdit.CoversAll el tag S ∧ S.card ≤ k := by
  rw [surface_budget _ _ (OneEdit.all_live el tag) (OneEdit.separated el tag)
    (OneEdit.safe_next el tag),OneEdit.decision el tag all]

end Slab

-- Scalar geometry below.

section Scalar

variable {V : Bool → Type} {Y : Type} (p : Problem Bool V Y Unit Unit)

theorem fixed_forever (b : Bool) (v : V b) (h : p.edit b v () = v) (w : List Unit) :
    w.foldl (p.edit b) v = v := by
  induction w with
  | nil => rfl
  | cons u w ih =>
    cases u
    rw [List.foldl_cons,h,ih]

theorem spaced (s : Separated p) (b : Bool) (x y : V b)
    (hx : p.edit b x () = x) (hy : p.edit b y () = y) (ne : x ≠ y) :
    2*p.tol < |p.task b x () - p.task b y ()| := by
  obtain ⟨w,_,h⟩ := s b x y ne
  rw [fixed_forever p b x hx w,fixed_forever p b y hy w] at h
  exact h

def between (x z y : ℝ) := (x ≤ y ∧ y ≤ z) ∨ (z ≤ y ∧ y ≤ x)

theorem near_between {x z y c : ℝ} (h : |x-z| ≤ c) (b : between x z y) :
    |x-y| ≤ c ∧ |z-y| ≤ c := by
  rw [abs_le] at h
  rw [abs_le,abs_le]
  rcases b with a|a <;> constructor <;> constructor <;> linarith

/-- In the sorted list of all fixed vertices, no third vertex can occur
between the endpoints of an admissible edge, even with tied readings. -/
theorem consecutive (s : Separated p) (a : V false) (b : V true)
    (f : fixed p (a,b)) (h : safe p (a,b)) :
    (∀ x, p.edit false x () = x →
      between (p.task false a ()) (p.task true b ()) (p.task false x ()) → x = a) ∧
    (∀ z, p.edit true z () = z →
      between (p.task false a ()) (p.task true b ()) (p.task true z ()) → z = b) := by
  constructor
  · intro x hx mid
    by_contra ne
    exact (not_lt_of_ge (near_between (h ()) mid).1)
      (spaced p s false a x (congrArg Prod.fst f) hx (Ne.symm ne))
  · intro z hz mid
    by_contra ne
    exact (not_lt_of_ge (near_between (h ()) mid).2)
      (spaced p s true b z (congrArg Prod.snd f) hz (Ne.symm ne))

end Scalar
end GeometryBoundary
end
-- Audit below.
#print axioms GeometryBoundary.lands
#print axioms GeometryBoundary.assembled
#print axioms GeometryBoundary.distinct_layers
#print axioms GeometryBoundary.unit_gain
#print axioms GeometryBoundary.saving
#print axioms GeometryBoundary.exclusive
#print axioms GeometryBoundary.split_layers
#print axioms GeometryBoundary.layer_budget
#print axioms GeometryBoundary.blend_bound
#print axioms GeometryBoundary.extrusion_idem
#print axioms GeometryBoundary.commutes
#print axioms GeometryBoundary.hits
#print axioms GeometryBoundary.sep_lift
#print axioms GeometryBoundary.line_safe
#print axioms GeometryBoundary.surface_safe
#print axioms GeometryBoundary.surface_budget
#print axioms GeometryBoundary.geometry_decision
#print axioms GeometryBoundary.fixed_forever
#print axioms GeometryBoundary.spaced
#print axioms GeometryBoundary.near_between
#print axioms GeometryBoundary.consecutive
