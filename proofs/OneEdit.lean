import Constrained
import Mathlib.Data.Fintype.Option

/-!
Round 5: independent verification of the proposed Set Cover reduction.
E = elements, J = set names, I = incidences. For the ordinary explicit input
take I = {ij : E × J // ij.1 ∈ sets ij.2}. The proof also permits duplicates.
This is an exact cost theorem about the machines of Round 3, via Round 4 A₁.
Complexity conventions and the size of the encoding are addressed separately.
-/
set_option autoImplicit false
noncomputable section
open scoped Classical
open Finset EditMemory Coupled
namespace OneEdit

variable {E J I : Type}

abbrev L (E J : Type) := E ⊕ Option J
abbrev R (I J : Type) := I ⊕ Option J
abbrev Query (E I J : Type) := L E J ⊕ R I J
abbrev Line (E I J : Type) := L E J × R I J

def lane (E I J : Type) : Bool → Type
  | false => L E J
  | true => R I J

instance : DecidableEq (lane E I J false) := (inferInstance : DecidableEq (L E J))
instance : DecidableEq (lane E I J true) := (inferInstance : DecidableEq (R I J))

instance [Fintype E] [Fintype I] [Fintype J] (b : Bool) :
    Fintype (lane E I J b) := by
  cases b <;> simp only [lane] <;> infer_instance

variable (el : I → E) (tag : I → J)

def basic (j : Option J) : Line E I J := (.inr j,.inr j)
def buy (j : J) : Line E I J := (.inr none,.inr (some j))
def useEdge (i : I) : Line E I J := (.inl (el i),.inl i)

def allowed : L E J → R I J → Prop
  | .inl e, .inl i => e = el i
  | .inr none, .inr _ => True
  | .inr (some j), .inr k => some j = k
  | _, _ => False

def editL : L E J → L E J
  | .inl _ => .inr none
  | .inr j => .inr j

def editR : R I J → R I J
  | .inl i => .inr (some (tag i))
  | .inr j => .inr j

def readL (x : L E J) : Query E I J → ℝ
  | .inl a => if x = a then 0 else 4
  | .inr b => if allowed el x b then 2 else 4

def readR (x : R I J) : Query E I J → ℝ
  | .inl a => if allowed el a x then 2 else 4
  | .inr b => if x = b then 0 else 4

def edit : ∀ b, lane E I J b → Unit → lane E I J b
  | false, x, _ => editL x
  | true, x, _ => editR tag x

def readout : ∀ b, lane E I J b → Query E I J → ℝ
  | false, x => readL el x
  | true, x => readR el x

def record : Query E I J → Finset Bool
  | .inl _ => {false}
  | .inr _ => {true}

def start : Query E I J → ∀ b, lane E I J b
  | .inl x, false => x
  | .inr x, true => x
  | .inl _, true => (Sum.inr none : R I J)
  | .inr _, false => (Sum.inr none : L E J)

def instanceOf : Problem Bool (lane E I J) (Query E I J) Unit (Query E I J) :=
  ⟨record,start,edit tag,readout el,1,by norm_num⟩

theorem idempotent (b : Bool) (v : lane E I J b) :
    (instanceOf el tag).edit b ((instanceOf el tag).edit b v ()) () =
      (instanceOf el tag).edit b v () := by
  cases b
  · change L E J at v
    cases v <;> rfl
  · change R I J at v
    cases v <;> rfl

theorem singleton_start (y : Query E I J) : ((instanceOf el tag).possible y).card = 1 := by
  cases y <;> simp [instanceOf,record]

theorem all_live : Trim (instanceOf el tag) := by
  intro b v
  cases b
  · exact ⟨.inl v,[],mem_singleton_self _,rfl⟩
  · exact ⟨.inr v,[],mem_singleton_self _,rfl⟩

theorem separated : Separated (instanceOf el tag) := by
  intro b v z h
  cases b
  · refine ⟨[], .inl v, ?_⟩
    change 2*(1:ℝ) < |readL el v (.inl v) - readL el z (.inl v)|
    norm_num [readL, Ne.symm h]
  · refine ⟨[], .inr v, ?_⟩
    change 2*(1:ℝ) < |readR el v (.inr v) - readR el z (.inr v)|
    norm_num [readR, Ne.symm h]

theorem safe_iff (x : L E J) (z : R I J) :
    safe (instanceOf el tag) (x,z) ↔ allowed el x z := by
  change (∀ q, |readL el x q - readR el z q| ≤ 2*(1:ℝ)) ↔ _
  constructor
  · intro h
    by_contra bad
    have t := h (.inl x)
    norm_num [readL,readR,bad] at t
  · intro h q
    rcases q with a|b
    · by_cases eq : x = a
      · subst a; norm_num [readL,readR,h]
      · by_cases k : allowed el a z <;> norm_num [readL,readR,eq,k]
    · by_cases eq : z = b
      · subst b; norm_num [readL,readR,h]
      · by_cases k : allowed el x b <;> norm_num [readL,readR,eq,k]

theorem use_forces_buy (i : I) :
    step (instanceOf el tag) () (useEdge el i) = buy (tag i) := rfl

theorem edges_exact (x : L E J) (z : R I J) :
    allowed el x z ↔
      (∃ k, (x,z) = basic k) ∨ (∃ j, (x,z) = buy j) ∨ (∃ i, (x,z) = useEdge el i) := by
  rcases x with e | (_|j) <;> rcases z with i | (_|k) <;>
    simp [allowed,basic,buy,useEdge,eq_comm]

theorem safe_next (e : Line E I J) (h : safe (instanceOf el tag) e) :
    safe (instanceOf el tag) (step (instanceOf el tag) () e) := by
  obtain ⟨x,z⟩ := e
  have ok := (edges_exact el x z).mp ((safe_iff el tag x z).mp h)
  rcases ok with ⟨k,hk⟩ | ⟨j,hj⟩ | ⟨i,hi⟩
  · rw [hk]
    change safe (instanceOf el tag) (basic k)
    exact (safe_iff el tag _ _).mpr ((edges_exact el _ _).mpr (.inl ⟨k,rfl⟩))
  · rw [hj]
    change safe (instanceOf el tag) (buy j)
    exact (safe_iff el tag _ _).mpr trivial
  · rw [hi,use_forces_buy]
    exact (safe_iff el tag _ _).mpr trivial

/- Forest certificate. The two ends have different depths.
Each vertex has at most one neighbor of smaller depth, ruling out
the maximum-depth vertex on any putative simple cycle. -/
def depthL : L E J → ℕ
  | .inr (some _) => 2
  | _ => 0

theorem edge_depth (x : L E J) (y : R I J) (_ : allowed el x y) : depthL x ≠ 1 := by
  rcases x with e|(_|j) <;> norm_num [depthL]

theorem left_parent (x : L E J) (y z : R I J) (h : 1 < depthL x)
    (hy : allowed el x y) (hz : allowed el x z) : y = z := by
  rcases x with e|(_|j) <;> simp [depthL] at h
  rcases y with i|i <;> rcases z with k|k <;> simp [allowed] at hy hz
  rw [← hy,← hz]

theorem right_parent (x y : L E J) (z : R I J) (hx : depthL x < 1) (hy : depthL y < 1)
    (h : allowed el x z) (k : allowed el y z) : x = y := by
  rcases x with i|(_|j) <;> rcases y with l|(_|r) <;> rcases z with t|t <;>
    simp [depthL,allowed] at hx hy h k ⊢
  exact h.trans k.symm

section Count
variable [Fintype E] [Fintype J] [Fintype I]

def CoversAll (S : Finset J) : Prop :=
  ∀ e, ∃ i, el i = e ∧ tag i ∈ S

def offset (I J : Type) [Fintype I] [Fintype J] : ℕ :=
  Fintype.card J + 1 + Fintype.card I

theorem offset_eq : Fintype.card (R I J) = offset I J := by
  simp [R,offset,Nat.add_comm]

def chosen (P : Finset (Line E I J)) : Finset J := univ.filter (fun j => buy j ∈ P)

def missed (S : Finset J) : Finset E :=
  univ.filter (fun e => ¬∃ i, el i = e ∧ tag i ∈ S)

-- Lower bound below.

abbrev Tokens (E I J : Type) := R I J ⊕ J ⊕ E

/-- Every incidence leaf and the private leaves z and q_j have their own
token. Purchases and uncovered elements get separate tokens. -/
def edgeLabel (t : Line E I J) : Tokens E I J :=
  match t with
  | (.inr none,.inr (some j)) => .inr (.inl j)
  | (_,r) => .inl r

def leftLabel (l : L E J) : Tokens E I J :=
  match l with
  | .inl e => .inr (.inr e)
  | .inr j => .inl (.inr j)

def labels (P : Finset (Line E I J)) : Finset (Tokens E I J) :=
  (P.image edgeLabel) ∪ ((left P).image leftLabel ∪ (right P).image Sum.inl)

theorem label_bound (P : Finset (Line E I J)) : (labels P).card ≤ price P := by
  unfold labels price
  exact (card_union_le _ _).trans (Nat.add_le_add card_image_le
    ((card_union_le _ _).trans (Nat.add_le_add card_image_le card_image_le)))

variable {P : Finset (Line E I J)}

theorem private_right (z : R I J)
    (h : ∀ x, edgeLabel ((x,z) : Line E I J) = .inl z) :
    (Sum.inl z : Tokens E I J) ∈ labels P := by
  by_cases hit : ∃ x, (x,z) ∈ P
  · obtain ⟨x,hx⟩ := hit
    exact mem_union.mpr (.inl (mem_image.mpr ⟨(x,z),hx,h x⟩))
  · exact mem_union.mpr (.inr (mem_union.mpr (.inr
      (mem_image_of_mem _ ((right_iff _ _).mpr hit)))))

theorem base_tokens (ok : Good (instanceOf el tag) P) (z : R I J) :
    (Sum.inl z : Tokens E I J) ∈ labels P := by
  rcases z with i | (_|j)
  · apply private_right
    rintro (a|(_|k)) <;> rfl
  · apply private_right
    rintro (a|(_|k)) <;> rfl
  · by_cases hit : ∃ z, (Sum.inr (some j),z) ∈ P
    · obtain ⟨z,hz⟩ := hit
      have r := (safe_iff el tag _ _).mp (ok.2.1 _ hz)
      rcases z with i|k
      · exact False.elim r
      · change some j = k at r
        subst k
        exact mem_union.mpr (.inl (mem_image.mpr ⟨_,hz,rfl⟩))
    · have h := (left_iff _ _).mpr hit
      exact mem_union.mpr (.inr (mem_union.mpr (.inl (mem_image.mpr ⟨_,h,rfl⟩))))

theorem missed_is_single (ok : Good (instanceOf el tag) P) (e : E)
    (he : e ∈ missed el tag (chosen P)) : Sum.inl e ∈ left P := by
  rw [left_iff]
  rintro ⟨z,hz⟩
  have r := (safe_iff el tag _ _).mp (ok.2.1 _ hz)
  rcases z with i|k
  · change e = el i at r
    subst e
    have t := ok.2.2 _ hz ()
    rw [show ((Sum.inl (el i),Sum.inl i) : Line E I J) = useEdge el i from rfl,
        use_forces_buy] at t
    exact (mem_filter.mp he).2 ⟨i,rfl,mem_filter.mpr ⟨mem_univ _,t⟩⟩
  · exact False.elim r

/-- Works even for a non-normalized P that omits any of the base edges. -/
theorem lower (ok : Good (instanceOf el tag) P) :
    offset I J + ((chosen P).card + (missed el tag (chosen P)).card) ≤ price P := by
  have h : (univ : Finset (R I J)).disjSum
      ((chosen P).disjSum (missed el tag (chosen P))) ⊆ labels P := by
    rintro (z|j|e) mem
    · exact base_tokens el tag ok z
    · have hj : j ∈ chosen P := by simpa using mem
      have a : buy j ∈ P := (mem_filter.mp hj).2
      exact mem_union.mpr (.inl (mem_image.mpr ⟨_,a,rfl⟩))
    · have he : e ∈ missed el tag (chosen P) := by simpa using mem
      have a := missed_is_single el tag ok e he
      exact mem_union.mpr (.inr (mem_union.mpr (.inl (mem_image.mpr ⟨_,a,rfl⟩))))
  have le := (card_le_card h).trans (label_bound P)
  rw [card_disjSum,card_disjSum,card_univ,offset_eq] at le
  exact le

omit [Fintype J] in
theorem complete_cover (all : Function.Surjective el) (S : Finset J) :
    ∃ T, CoversAll el tag T ∧ T.card ≤ S.card + (missed el tag S).card := by
  let extra (e : E) := tag (all e).choose
  refine ⟨S ∪ (missed el tag S).image extra,?_,
    (card_union_le _ _).trans (Nat.add_le_add_left card_image_le _)⟩
  intro e
  by_cases h : ∃ i, el i = e ∧ tag i ∈ S
  · obtain ⟨i,r,hj⟩ := h
    exact ⟨i,r,mem_union.mpr (.inl hj)⟩
  · have m : e ∈ missed el tag S := mem_filter.mpr ⟨mem_univ _,h⟩
    exact ⟨(all e).choose,(all e).choose_spec,
      mem_union.mpr (.inr (mem_image_of_mem extra m))⟩

-- Upper bound below.

def active (S : Finset J) : Finset I := univ.filter (fun i => tag i ∈ S)

def plan (S : Finset J) : Finset (Line E I J) :=
  (univ.image basic) ∪ (S.image buy) ∪ ((active tag S).image (useEdge el))

omit [Fintype E] in
theorem plan_good (S : Finset J) : Good (instanceOf el tag) (plan el tag S) := by
  refine ⟨?_,?_,?_⟩
  · intro y h0 h1
    cases y <;> simp [instanceOf,record] at h0 h1
  · intro e he
    rcases mem_union.mp he with h|h
    · rcases mem_union.mp h with hb|hb
      · obtain ⟨k,_,rfl⟩ := mem_image.mp hb
        apply (safe_iff el tag _ _).mpr
        cases k <;> simp [allowed]
      · obtain ⟨j,_,rfl⟩ := mem_image.mp hb
        exact (safe_iff el tag _ _).mpr trivial
    · obtain ⟨i,_,rfl⟩ := mem_image.mp h
      exact (safe_iff el tag _ _).mpr rfl
  · intro e he u
    rcases mem_union.mp he with h|h
    · rcases mem_union.mp h with hb|hb
      · obtain ⟨k,hk,rfl⟩ := mem_image.mp hb
        exact mem_union.mpr (.inl (mem_union.mpr (.inl (mem_image_of_mem _ hk))))
      · obtain ⟨j,hj,rfl⟩ := mem_image.mp hb
        exact mem_union.mpr (.inl (mem_union.mpr (.inr (mem_image_of_mem _ hj))))
    · obtain ⟨i,hi,rfl⟩ := mem_image.mp h
      have ht : tag i ∈ S := (mem_filter.mp hi).2
      exact mem_union.mpr (.inl (mem_union.mpr (.inr (mem_image_of_mem _ ht))))

theorem upper {S : Finset J} (h : CoversAll el tag S) :
    price (plan el tag S) ≤ offset I J + S.card := by
  have hl : left (plan el tag S) = ∅ := by
    apply eq_empty_of_forall_notMem
    rintro (e|k) hx
    · obtain ⟨i,rfl,hi⟩ := h e
      have ha : i ∈ active tag S := mem_filter.mpr ⟨mem_univ _,hi⟩
      exact (left_iff _ _).mp hx ⟨.inl i,mem_union.mpr (.inr (mem_image_of_mem _ ha))⟩
    · have ha : basic k ∈ plan el tag S :=
        mem_union.mpr (.inl (mem_union.mpr (.inl (mem_image_of_mem _ (mem_univ k)))))
      exact (left_iff _ _).mp hx ⟨.inr k,ha⟩
  have hr : right (plan el tag S) ⊆
      (univ \ active tag S).image (fun i => (Sum.inl i : R I J)) := by
    rintro (i|k) hx
    · apply mem_image.mpr
      refine ⟨i,mem_sdiff.mpr ⟨mem_univ _,?_⟩,rfl⟩
      intro hi
      have ha : useEdge el i ∈ plan el tag S := mem_union.mpr (.inr (mem_image_of_mem _ hi))
      exact (right_iff _ _).mp hx ⟨.inl (el i),ha⟩
    · have ha : basic k ∈ plan el tag S :=
        mem_union.mpr (.inl (mem_union.mpr (.inl (mem_image_of_mem _ (mem_univ k)))))
      exact ((right_iff _ _).mp hx ⟨.inr k,ha⟩).elim
  have br : (right (plan el tag S)).card ≤ (univ \ active tag S).card :=
    (card_le_card hr).trans card_image_le
  have bp : (plan el tag S).card ≤
      ((univ : Finset (Option J)).card + S.card) + (active tag S).card :=
    (card_union_le _ _).trans (Nat.add_le_add
      ((card_union_le _ _).trans (Nat.add_le_add card_image_le card_image_le)) card_image_le)
  have c := card_sdiff_add_card_eq_card (subset_univ (active tag S))
  rw [card_univ] at c
  rw [card_univ,Fintype.card_option] at bp
  unfold price offset
  rw [hl,card_empty]
  omega

/-- General budget identity: no subtraction and no hidden nonempty assumptions. -/
theorem exact_budget (all : Function.Surjective el) (n : ℕ) :
    Feasible (instanceOf el tag) n ↔
      ∃ S : Finset J, CoversAll el tag S ∧ offset I J + S.card ≤ n := by
  rw [pair_budget _ (all_live el tag) (separated el tag)]
  constructor
  · rintro ⟨P,h,c⟩
    obtain ⟨S,hs,le⟩ := complete_cover el tag all (chosen P)
    exact ⟨S,hs,(Nat.add_le_add_left le _).trans ((lower el tag h).trans c)⟩
  · rintro ⟨S,h,c⟩
    exact ⟨plan el tag S,plan_good el tag S,(upper el tag h).trans c⟩

theorem decision (all : Function.Surjective el) (k : ℕ) :
    Feasible (instanceOf el tag) (offset I J + k) ↔
      ∃ S : Finset J, CoversAll el tag S ∧ S.card ≤ k := by
  simp only [exact_budget el tag all,Nat.add_le_add_iff_left]

/-- The requested value identity, for any certified minimum set cover. -/
theorem exact_cost (all : Function.Surjective el) {τ : ℕ}
    (minCov : IsLeast {k | ∃ S : Finset J, CoversAll el tag S ∧ S.card = k} τ) :
    IsLeast {n | Feasible (instanceOf el tag) n}
      (Fintype.card J + 1 + Fintype.card I + τ) := by
  obtain ⟨S,hS,he⟩ := minCov.1
  constructor
  · exact (exact_budget el tag all _).mpr ⟨S,hS,by unfold offset; rw [he]⟩
  · intro n hn
    obtain ⟨T,ht,hc⟩ := (exact_budget el tag all n).mp hn
    have le : τ ≤ T.card := minCov.2 ⟨T,ht,rfl⟩
    exact (Nat.add_le_add_left le _).trans hc

omit [Fintype E] [Fintype I] in
theorem has_min (all : Function.Surjective el) :
    ∃ τ, IsLeast {k | ∃ S : Finset J, CoversAll el tag S ∧ S.card = k} τ := by
  let s := univ.filter (CoversAll el tag)
  have h : (univ : Finset J) ∈ s := by
    refine mem_filter.mpr ⟨mem_univ _,?_⟩
    intro e
    exact ⟨(all e).choose,(all e).choose_spec,mem_univ _⟩
  obtain ⟨S,hS,le⟩ := exists_min_image s Finset.card ⟨_,h⟩
  refine ⟨S.card,⟨S,(mem_filter.mp hS).2,rfl⟩,?_⟩
  rintro _ ⟨T,hT,rfl⟩
  exact le T (mem_filter.mpr ⟨mem_univ _,hT⟩)

end Count
end OneEdit
end
-- Audit below.
#print axioms OneEdit.idempotent
#print axioms OneEdit.singleton_start
#print axioms OneEdit.all_live
#print axioms OneEdit.separated
#print axioms OneEdit.safe_iff
#print axioms OneEdit.use_forces_buy
#print axioms OneEdit.edges_exact
#print axioms OneEdit.safe_next
#print axioms OneEdit.edge_depth
#print axioms OneEdit.left_parent
#print axioms OneEdit.right_parent
#print axioms OneEdit.offset_eq
#print axioms OneEdit.label_bound
#print axioms OneEdit.private_right
#print axioms OneEdit.base_tokens
#print axioms OneEdit.missed_is_single
#print axioms OneEdit.lower
#print axioms OneEdit.complete_cover
#print axioms OneEdit.plan_good
#print axioms OneEdit.upper
#print axioms OneEdit.exact_budget
#print axioms OneEdit.decision
#print axioms OneEdit.exact_cost
#print axioms OneEdit.has_min
