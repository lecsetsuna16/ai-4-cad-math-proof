import EditMemory
import Mathlib.Data.Fintype.Sum

/-!
Round 4. Exact memory with two hidden branches, no joint reachability.
This module uses the same machine and correctness quantifiers as Round 3.
Blocks of size two must evolve by exact simultaneous images. A singleton
may enter a pair, hence a family of independently charged orbits is too costly.
-/
set_option autoImplicit false
noncomputable section
open Finset EditMemory
open scoped Classical
namespace Coupled
variable {V : Bool → Type} {Y U Q M : Type} (p : Problem Bool V Y U Q)
variable [∀ b, Fintype (V b)]

/-- Restrict each branch to its individually reachable values. -/
def Trim : Prop :=
  ∀ b v, ∃ (y : Y) (w : List U), b ∈ p.possible y ∧ w.foldl (p.edit b) (p.initial y b) = v

def step (u : U) (e : V false × V true) :=
  (p.edit false e.1 u, p.edit true e.2 u)

def safe (e : V false × V true) : Prop :=
  ∀ q, |p.task false e.1 q - p.task true e.2 q| ≤ 2*p.tol

def Good (P : Finset (V false × V true)) : Prop :=
  (∀ y, false ∈ p.possible y → true ∈ p.possible y →
    (p.initial y false,p.initial y true) ∈ P) ∧
  (∀ e ∈ P, safe p e) ∧ (∀ e ∈ P, ∀ u, step p u e ∈ P)

section Counting
variable {A B : Type} [Fintype A] [Fintype B] (P : Finset (A × B))

def left := univ.filter (fun a => ¬∃ b, (a,b) ∈ P)
def right := univ.filter (fun b => ¬∃ a, (a,b) ∈ P)

theorem left_iff (a : A) : a ∈ left P ↔ ¬∃ b, (a,b) ∈ P := by simp [left]
theorem right_iff (b : B) : b ∈ right P ↔ ¬∃ a, (a,b) ∈ P := by simp [right]

abbrev Slot := (↥P) ⊕ (↥(left P)) ⊕ (↥(right P))

def price := P.card + ((left P).card + (right P).card)

theorem slots : Fintype.card (Slot P) = price P := by
  simp [Slot,price]

end Counting

section Upper
variable {P : Finset (V false × V true)}

def Holds (s : Slot P) : ∀ b, V b → Prop
  | false, v => match s with
    | .inl e => e.val.1 = v
    | .inr (.inl x) => x.val = v
    | .inr (.inr _) => False
  | true, v => match s with
    | .inl e => e.val.2 = v
    | .inr (.inl _) => False
    | .inr (.inr y) => y.val = v

theorem has_slot (P : Finset (V false × V true)) (b : Bool) (v : V b) :
    ∃ s : Slot P, Holds s b v := by
  cases b
  · by_cases h : ∃ z, (v,z) ∈ P
    · obtain ⟨z,hz⟩ := h
      exact ⟨.inl ⟨(v,z),hz⟩,rfl⟩
    · exact ⟨.inr (.inl ⟨v,(left_iff P v).mpr h⟩),rfl⟩
  · by_cases h : ∃ x, (x,v) ∈ P
    · obtain ⟨x,hx⟩ := h
      exact ⟨.inl ⟨(x,v),hx⟩,rfl⟩
    · exact ⟨.inr (.inr ⟨v,(right_iff P v).mpr h⟩),rfl⟩

theorem start_slot (ok : Good p P) (y : Y) :
    ∃ s : Slot P, ∀ b ∈ p.possible y, Holds s b (p.initial y b) := by
  by_cases l : false ∈ p.possible y
  · by_cases r : true ∈ p.possible y
    · exact ⟨.inl ⟨_,ok.1 y l r⟩, by intro b _; cases b <;> rfl⟩
    · obtain ⟨s,hs⟩ := has_slot P false (p.initial y false)
      exact ⟨s,by intro b h; cases b; exact hs; exact (r h).elim⟩
  · obtain ⟨s,hs⟩ := has_slot P true (p.initial y true)
    exact ⟨s,by intro b h; cases b; exact (l h).elim; exact hs⟩

theorem next_slot (ok : Good p P) (s : Slot P) (u : U) :
    ∃ t : Slot P, ∀ b v, Holds s b v → Holds t b (p.edit b v u) := by
  rcases s with e | x | z
  · refine ⟨.inl ⟨_,ok.2.2 e.val e.property u⟩,?_⟩
    intro b v hv
    cases b <;> simp only [Holds] at hv <;> subst v <;> rfl
  · obtain ⟨t,ht⟩ := has_slot P false (p.edit false x.val u)
    refine ⟨t,?_⟩
    intro b v hv
    cases b
    · change x.val = v at hv
      subst v
      exact ht
    · exact False.elim hv
  · obtain ⟨t,ht⟩ := has_slot P true (p.edit true z.val u)
    refine ⟨t,?_⟩
    intro b v hv
    cases b
    · exact False.elim hv
    · change z.val = v at hv
      subst v
      exact ht

def decode (s : Slot P) (q : Q) : ℝ :=
  match s with
  | .inl e => (p.task false e.val.1 q + p.task true e.val.2 q)/2
  | .inr (.inl x) => p.task false x.val q
  | .inr (.inr z) => p.task true z.val q

theorem decode_ok (ok : Good p P) (s : Slot P) (q : Q) (b : Bool) (v : V b)
    (h : Holds s b v) : |decode p s q - p.task b v q| ≤ p.tol := by
  rcases s with e | x | z
  · have a := abs_le.mp (ok.2.1 e.val e.property q)
    cases b <;> simp only [Holds] at h <;> subst v <;>
      rw [decode,abs_le] <;> constructor <;> linarith
  · cases b
    · change x.val = v at h
      subst v
      simpa [decode] using p.nonneg
    · exact False.elim h
  · cases b
    · exact False.elim h
    · change z.val = v at h
      subst v
      simpa [decode] using p.nonneg

theorem construct (ok : Good p P) : ∃ a : Machine Y U Q (Slot P), Correct p a := by
  let start (y : Y) := (start_slot p ok y).choose
  let tick (s : Slot P) (u : U) := (next_slot p ok s u).choose
  have run (w : List U) (s : Slot P) (b : Bool) (v : V b) (hv : Holds s b v) :
      Holds (w.foldl tick s) b (w.foldl (p.edit b) v) := by
    induction w generalizing s v with
    | nil => exact hv
    | cons u w ih =>
        exact ih (tick s u) _ ((next_slot p ok s u).choose_spec b v hv)
  refine ⟨⟨start,tick,decode p⟩,?_⟩
  intro y b hb w q
  exact decode_ok p ok _ q _ _ (run w (start y) b _ ((start_slot p ok y).choose_spec b hb))

end Upper

-- Lower bound below.

section Lower
variable (a : Machine Y U Q M)

/-- Extract exactly the pairs witnessed by two (possibly different) histories. -/
def pairs : Finset (V false × V true) :=
  univ.filter (fun e => ∃ s, live p a s false e.1 ∧ live p a s true e.2)

theorem mem_pairs (e : V false × V true) :
    e ∈ pairs p a ↔ ∃ s, live p a s false e.1 ∧ live p a s true e.2 := by
  simp [pairs]

theorem extract (ha : Correct p a) : Good p (pairs p a) := by
  refine ⟨?_,?_,?_⟩
  · intro y h0 h1
    exact (mem_pairs p a _).mpr ⟨a.start y,⟨y,[],h0,rfl,rfl⟩,⟨y,[],h1,rfl,rfl⟩⟩
  · intro e he
    obtain ⟨s,l,r⟩ := (mem_pairs p a _).mp he
    exact near_live p ha l r
  · intro e he u
    obtain ⟨s,l,r⟩ := (mem_pairs p a _).mp he
    exact (mem_pairs p a _).mpr ⟨a.tick s u,forward p l [u],forward p r [u]⟩

def Witness (s : M) : Slot (pairs p a) → Prop
  | .inl e => live p a s false e.val.1 ∧ live p a s true e.val.2
  | .inr (.inl x) => live p a s false x.val ∧ ¬∃ z, live p a s true z
  | .inr (.inr z) => live p a s true z.val ∧ ¬∃ x, live p a s false x

theorem realize (trim : Trim p) (e : Slot (pairs p a)) : ∃ s, Witness p a s e := by
  rcases e with t | x | z
  · exact (mem_pairs p a _).mp t.property
  · obtain ⟨y,w,hb,hw⟩ := trim false x.val
    have l : live p a (w.foldl a.tick (a.start y)) false x.val := ⟨y,w,hb,rfl,hw⟩
    refine ⟨_,l,?_⟩
    rintro ⟨v,hv⟩
    exact (left_iff _ _).mp x.property ⟨v,(mem_pairs p a _).mpr ⟨_,l,hv⟩⟩
  · obtain ⟨y,w,hb,hw⟩ := trim true z.val
    have r : live p a (w.foldl a.tick (a.start y)) true z.val := ⟨y,w,hb,rfl,hw⟩
    refine ⟨_,r,?_⟩
    rintro ⟨v,hv⟩
    exact (right_iff _ _).mp z.property ⟨v,(mem_pairs p a _).mpr ⟨_,hv,r⟩⟩

theorem distinct (sep : Separated p) (ha : Correct p a) (s : M)
    (i j : Slot (pairs p a)) (l : Witness p a s i) (r : Witness p a s j) : i = j := by
  rcases i with e | x | z <;> rcases j with t | v | w <;> simp only [Witness] at l r
  · have eq : e = t := Subtype.ext (Prod.ext (unique_live p sep ha l.1 r.1)
        (unique_live p sep ha l.2 r.2))
    rw [eq]
  · exact (r.2 ⟨_,l.2⟩).elim
  · exact (r.2 ⟨_,l.1⟩).elim
  · exact (l.2 ⟨_,r.2⟩).elim
  · have eq : x = v := Subtype.ext (unique_live p sep ha l.1 r.1)
    rw [eq]
  · exact (l.2 ⟨_,r.1⟩).elim
  · exact (l.2 ⟨_,r.1⟩).elim
  · exact (l.2 ⟨_,r.1⟩).elim
  · have eq : z = w := Subtype.ext (unique_live p sep ha l.1 r.1)
    rw [eq]

theorem lower [Fintype M] (trim : Trim p) (sep : Separated p) (ha : Correct p a) :
    price (pairs p a) ≤ Fintype.card M := by
  rw [← slots]
  let rep (e : Slot (pairs p a)) := (realize p a trim e).choose
  have spec (e) : Witness p a (rep e) e := (realize p a trim e).choose_spec
  apply Fintype.card_le_of_injective rep
  intro i j eq
  exact distinct p a sep ha (rep j) i j (eq ▸ spec i) (spec j)

end Lower

/-- Exact for arbitrary deterministic updates, possibly irreversible, on two branches. -/
theorem pair_budget (trim : Trim p) (sep : Separated p) (n : ℕ) :
    Feasible p n ↔ ∃ P, Good p P ∧ price P ≤ n := by
  constructor
  · rintro ⟨M,i,a,ha,c⟩
    letI := i
    exact ⟨pairs p a,extract p a ha,(lower p a trim sep ha).trans c⟩
  · rintro ⟨P,h,c⟩
    obtain ⟨a,ha⟩ := construct p h
    exact ⟨Slot P,inferInstance,a,ha,(slots P).le.trans c⟩

-- More results below.

section Reachability
abbrev Pair (V : Bool → Type) := V false × V true

def goes (b : Bool) (a z : V b) : Prop :=
  ∃ w : List U, w.foldl (p.edit b) a = z

def reach (e f : Pair V) : Prop :=
  ∃ w : List U, w.foldl (fun t u => step p u t) e = f

def forced (e : Pair V) : Prop :=
  ∃ y, false ∈ p.possible y ∧ true ∈ p.possible y ∧
    reach p (p.initial y false,p.initial y true) e

/-- Each single-coordinate transition stays in its own strongly connected component.
No pairwise reversibility, joint control, or common undo command is assumed. -/
def recurrent : Prop := ∀ b (x z : V b), goes p b x z → goes p b z x

omit [∀ b, Fintype (V b)] in
theorem refl (e : Pair V) : reach p e e := ⟨[],rfl⟩

omit [∀ b, Fintype (V b)] in
theorem trans {e f g : Pair V} (h : reach p e f) (k : reach p f g) : reach p e g := by
  obtain ⟨v,rfl⟩ := h
  obtain ⟨w,rfl⟩ := k
  exact ⟨v++w,List.foldl_append⟩

omit [∀ b, Fintype (V b)] in
theorem single {b : Bool} {x y z : V b} (h : goes p b x y) (k : goes p b y z) :
    goes p b x z := by
  obtain ⟨v,rfl⟩ := h
  obtain ⟨w,rfl⟩ := k
  exact ⟨v++w,List.foldl_append⟩

omit [∀ b, Fintype (V b)] in
theorem projected (w : List U) (e : Pair V) :
    w.foldl (fun t u => step p u t) e =
      (w.foldl (p.edit false) e.1,w.foldl (p.edit true) e.2) := by
  induction w generalizing e with
  | nil => rfl
  | cons u w ih => exact ih (step p u e)

omit [∀ b, Fintype (V b)] in
theorem projection {e f : Pair V} (h : reach p e f) :
    goes p false e.1 f.1 ∧ goes p true e.2 f.2 := by
  obtain ⟨w,rfl⟩ := h
  rw [projected]
  exact ⟨⟨w,rfl⟩,⟨w,rfl⟩⟩

omit [∀ b, Fintype (V b)] in
theorem forced_push {e f : Pair V} (h : forced p e) (k : reach p e f) : forced p f := by
  obtain ⟨y,l,r,t⟩ := h
  exact ⟨y,l,r,trans p t k⟩

variable {P : Finset (Pair V)}

omit [∀ b, Fintype (V b)] in
theorem forward_closed (ok : Good p P) {e f : Pair V} (he : e ∈ P)
    (h : reach p e f) : f ∈ P := by
  obtain ⟨w,rfl⟩ := h
  induction w generalizing e with
  | nil => exact he
  | cons u w ih => exact ih (ok.2.2 e he u)

omit [∀ b, Fintype (V b)] in
theorem must_pay (ok : Good p P) {e : Pair V} (h : forced p e) : e ∈ P := by
  obtain ⟨y,l,r,t⟩ := h
  exact forward_closed p ok (ok.1 y l r) t

def mandatory := univ.filter (forced p)

theorem possible_iff (trim : Trim p) (sep : Separated p) :
    (∃ n, Feasible p n) ↔ ∀ e, forced p e → safe p e := by
  constructor
  · rintro ⟨n,h⟩ e he
    obtain ⟨P,ok,_⟩ := (pair_budget p trim sep n).mp h
    exact ok.2.1 e (must_pay p ok he)
  · intro allSafe
    refine ⟨price (mandatory p),(pair_budget p trim sep _).mpr
      ⟨mandatory p, ⟨?_,?_,?_⟩,le_rfl⟩⟩
    · intro y l r
      exact mem_filter.mpr ⟨mem_univ _,y,l,r,refl p _⟩
    · exact fun e he => allSafe e (mem_filter.mp he).2
    · intro e he u
      exact mem_filter.mpr ⟨mem_univ _,forced_push p (mem_filter.mp he).2 ⟨[u],rfl⟩⟩

/-- Delete the entire backwards cone of one non-mandatory pair. -/
def cut (P : Finset (Pair V)) (e : Pair V) := P.filter (fun f => ¬reach p f e)

omit [∀ b, Fintype (V b)] in
theorem cut_good (ok : Good p P) {e : Pair V} (free : ¬forced p e) :
    Good p (cut p P e) := by
  refine ⟨?_,?_,?_⟩
  · intro y l r
    exact mem_filter.mpr ⟨ok.1 y l r, fun t => free ⟨y,l,r,t⟩⟩
  · exact fun x h => ok.2.1 _ (mem_filter.mp h).1
  · intro x h u
    obtain ⟨mem,not⟩ := mem_filter.mp h
    exact mem_filter.mpr ⟨ok.2.2 x mem u, fun v => not (trans p ⟨[u],rfl⟩ v)⟩

omit [∀ b, Fintype (V b)] in
theorem cut_strict {e : Pair V} (he : e ∈ P) : (cut p P e).card < P.card := by
  apply card_lt_card
  refine ⟨filter_subset _ _,?_⟩
  intro h
  exact (mem_filter.mp (h he)).2 (refl p _)

end Reachability

section Pruning
variable {A B : Type} [Fintype A] [Fintype B] {S T : Finset (A × B)}

theorem left_charge (_sub : T ⊆ S) :
    (left T).card ≤ (left S).card + (S \ T).card := by
  have inc : left T ⊆ left S ∪ (S \ T).image Prod.fst := by
    intro x hx
    by_cases h : x ∈ left S
    · exact mem_union.mpr (.inl h)
    · obtain ⟨y,hy⟩ := not_not.mp (mt (left_iff _ _).mpr h)
      have hn : (x,y) ∉ T := fun hxy => (left_iff _ _).mp hx ⟨y,hxy⟩
      exact mem_union.mpr (.inr (mem_image.mpr ⟨(x,y),mem_sdiff.mpr ⟨hy,hn⟩,rfl⟩))
  exact (card_le_card inc).trans ((card_union_le _ _).trans
    (Nat.add_le_add_left card_image_le _))

theorem right_charge (_sub : T ⊆ S) :
    (right T).card ≤ (right S).card + (S \ T).card := by
  have inc : right T ⊆ right S ∪ (S \ T).image Prod.snd := by
    intro x hx
    by_cases h : x ∈ right S
    · exact mem_union.mpr (.inl h)
    · obtain ⟨y,hy⟩ := not_not.mp (mt (right_iff _ _).mpr h)
      have hn : (y,x) ∉ T := fun hyx => (right_iff _ _).mp hx ⟨y,hyx⟩
      exact mem_union.mpr (.inr (mem_image.mpr ⟨(y,x),mem_sdiff.mpr ⟨hy,hn⟩,rfl⟩))
  exact (card_le_card inc).trans ((card_union_le _ _).trans
    (Nat.add_le_add_left card_image_le _))

/-- Keeping either projection intact pays for all newly uncovered singletons. -/
theorem no_extra (sub : T ⊆ S) (keep : left T ⊆ left S ∨ right T ⊆ right S) :
    price T ≤ price S := by
  have h := card_sdiff_add_card_eq_card sub
  unfold price
  rcases keep with l|r
  · have x := card_le_card l
    have y := right_charge sub
    omega
  · have x := card_le_card r
    have y := left_charge sub
    omega

end Pruning

-- Matching below.

section Normal
variable {P : Finset (Pair V)}

def Thin (P : Finset (Pair V)) : Prop :=
  ∀ T, Good p T → price T ≤ price P → P.card ≤ T.card

theorem trim_pairs (ok : Good p P) :
    ∃ S, Good p S ∧ Thin p S ∧ price S ≤ price P := by
  let pool := univ.filter (fun T => Good p T ∧ price T ≤ price P)
  have hp : P ∈ pool := mem_filter.mpr ⟨mem_univ _,ok,le_rfl⟩
  obtain ⟨S,hs,best⟩ := exists_min_image pool Finset.card ⟨P,hp⟩
  have h : Good p S ∧ price S ≤ price P := (mem_filter.mp hs).2
  exact ⟨S,h.1,fun T g le => best T (mem_filter.mpr ⟨mem_univ _,g,le.trans h.2⟩),h.2⟩

/-- An optional pair must protect some values on BOTH sides. No recurrence needed. -/
theorem indispensable (ok : Good p P) (thin : Thin p P) {e : Pair V}
    (he : e ∈ P) (free : ¬forced p e) :
    (¬left (cut p P e) ⊆ left P) ∧ (¬right (cut p P e) ⊆ right P) := by
  have h : ¬ (left (cut p P e) ⊆ left P ∨ right (cut p P e) ⊆ right P) := by
    intro keep
    have le := no_extra (S:=P) (T:=cut p P e) (filter_subset _ _) keep
    exact (not_le.mpr (cut_strict p he)) (thin _ (cut_good p ok free) le)
  exact ⟨fun i => h (.inl i),fun i => h (.inr i)⟩

/-- An optional pair e monopolizes its two coordinate components up to joint
reachability. The orientations here are f -> e. -/
def Normal (P : Finset (Pair V)) : Prop :=
  ∀ e ∈ P, ¬forced p e → ∀ f ∈ P,
    goes p false f.1 e.1 ∨ goes p true f.2 e.2 → reach p f e

theorem thin_normal (recurr : recurrent p) (ok : Good p P) (thin : Thin p P) :
    Normal p P := by
  intro e he free f hf share
  by_contra h
  have rem : f ∈ cut p P e := mem_filter.mpr ⟨hf,h⟩
  have gc := cut_good p ok free
  obtain ⟨l,r⟩ := indispensable p ok thin he free
  rcases share with hl|hr
  · apply l
    intro x hx
    apply (left_iff P x).mpr
    rintro ⟨z,hz⟩
    have k := (left_iff _ _).mp hx
    have back : reach p (x,z) e :=
      Classical.byContradiction fun miss => k ⟨z,mem_filter.mpr ⟨hz,miss⟩⟩
    have g := single p hl (recurr _ _ _ (projection p back).1)
    obtain ⟨w,hw⟩ := g
    have t := forward_closed p gc rem
      (show reach p f (w.foldl (fun t u => step p u t) f) from ⟨w,rfl⟩)
    rw [projected,hw] at t
    exact k ⟨_,t⟩
  · apply r
    intro z hz
    apply (right_iff P z).mpr
    rintro ⟨x,hx⟩
    have k := (right_iff _ _).mp hz
    have back : reach p (x,z) e :=
      Classical.byContradiction fun miss => k ⟨x,mem_filter.mpr ⟨hx,miss⟩⟩
    have g := single p hr (recurr _ _ _ (projection p back).2)
    obtain ⟨w,hw⟩ := g
    have t := forward_closed p gc rem
      (show reach p f (w.foldl (fun t u => step p u t) f) from ⟨w,rfl⟩)
    rw [projected,hw] at t
    exact k ⟨_,t⟩

omit [∀ b, Fintype (V b)] in
theorem sink (recurr : recurrent p) (ok : Good p P) (nm : Normal p P)
    {e f : Pair V} (he : e ∈ P) (free : ¬forced p e) (h : reach p e f) :
    reach p f e ∧ ¬forced p f := by
  have back := nm e he free f (forward_closed p ok he h)
    (.inl (recurr _ _ _ (projection p h).1))
  exact ⟨back,fun hh => free (forced_push p hh back)⟩

end Normal
-- Packing below.

section Packing

def Apart {A B : Type} (C D : Finset (A × B)) : Prop :=
  ∀ e ∈ C, ∀ f ∈ D, e.1 ≠ f.1 ∧ e.2 ≠ f.2

def orbit (e : Pair V) := univ.filter (reach p e)

theorem mem_orbit {e f : Pair V} : f ∈ orbit p e ↔ reach p e f := by
  simp [orbit]

theorem mem_base {e : Pair V} : e ∈ mandatory p ↔ forced p e := by
  simp [mandatory]

/-- Nonempty, safe, strongly connected and closed under every simultaneous update. -/
def Edge (C : Finset (Pair V)) : Prop :=
  C.Nonempty ∧ ∀ e ∈ C, safe p e ∧ orbit p e = C

/-- A matching is represented by its edges, each carrying both projections.
Parallel edges are different sink components in the same product of components. -/
def Matching (D : Finset (Finset (Pair V))) : Prop :=
  (∀ C ∈ D, Edge p C ∧ Apart C (mandatory p)) ∧
  ∀ C ∈ D, ∀ K ∈ D, C ≠ K → Apart C K

def collect (D : Finset (Finset (Pair V))) := mandatory p ∪ D.biUnion id

variable {P : Finset (Pair V)}

theorem edge_of_optional (rc : recurrent p) (ok : Good p P) (nm : Normal p P)
    {e : Pair V} (he : e ∈ P) (fr : ¬forced p e) :
    Edge p (orbit p e) ∧ Apart (orbit p e) (mandatory p) := by
  have aux (f : Pair V) (hf : f ∈ orbit p e) :
      f ∈ P ∧ reach p f e ∧ ¬forced p f := by
    have h := (mem_orbit p).mp hf
    exact ⟨forward_closed p ok he h,sink p rc ok nm he fr h⟩
  constructor
  · refine ⟨⟨e,(mem_orbit p).mpr (refl p e)⟩,?_⟩
    intro f hf
    obtain ⟨fp,h,_⟩ := aux f hf
    refine ⟨ok.2.1 f fp,?_⟩
    ext z
    rw [mem_orbit,mem_orbit]
    exact ⟨trans p ((mem_orbit p).mp hf), trans p h⟩
  · intro f hf g hg
    obtain ⟨fp,_,free⟩ := aux f hf
    have fg := (mem_base p).mp hg
    have back := nm f fp free g (must_pay p ok fg)
    constructor
    · intro eq
      exact free (forced_push p fg (back (.inl ⟨[],eq.symm⟩)))
    · intro eq
      exact free (forced_push p fg (back (.inr ⟨[],eq.symm⟩)))

def parts (P : Finset (Pair V)) :=
  (P.filter (fun e => ¬forced p e)).image (orbit p)

theorem member_part (C : Finset (Pair V)) :
    C ∈ parts p P ↔ ∃ e ∈ P, ¬forced p e ∧ orbit p e = C := by
  simp [parts,and_assoc]

theorem normal_packs (rc : recurrent p) (ok : Good p P) (nm : Normal p P) :
    Matching p (parts p P) ∧ collect p (parts p P) = P := by
  have each (C) (hc : C ∈ parts p P) : Edge p C ∧ Apart C (mandatory p) := by
    obtain ⟨e,he,fr,rfl⟩ := (member_part p C).mp hc
    exact edge_of_optional p rc ok nm he fr
  have inc (C) (hc : C ∈ parts p P) (f) (hf : f ∈ C) : f ∈ P := by
    obtain ⟨e,he,_,rfl⟩ := (member_part p C).mp hc
    exact forward_closed p ok he ((mem_orbit p).mp hf)
  refine ⟨⟨each,?_⟩,?_⟩
  · intro C hc K hk ne f hf g hg
    have free : ¬forced p f := by
      intro h
      exact ((each C hc).2 f hf f ((mem_base p).mpr h)).1 rfl
    have back := nm f (inc C hc f hf) free g (inc K hk g hg)
    have impossible (q : reach p g f) : False := by
      have h := (mem_orbit p).mpr q
      rw [((each K hk).1.2 g hg).2] at h
      exact ne ((((each C hc).1.2 f hf).2).symm.trans (((each K hk).1.2 f h).2))
    exact ⟨fun e => impossible (back (.inl ⟨[],e.symm⟩)),
      fun e => impossible (back (.inr ⟨[],e.symm⟩))⟩
  · ext e
    constructor
    · intro h
      rcases mem_union.mp h with hb|ht
      · exact must_pay p ok ((mem_base p).mp hb)
      · obtain ⟨C,hc,he⟩ := mem_biUnion.mp ht
        exact inc C hc e he
    · intro h
      by_cases f : forced p e
      · exact mem_union.mpr (.inl ((mem_base p).mpr f))
      · exact mem_union.mpr (.inr (mem_biUnion.mpr
          ⟨orbit p e,(member_part p _).mpr ⟨e,h,f,rfl⟩,(mem_orbit p).mpr (refl p _)⟩))

theorem packs_good {D : Finset (Finset (Pair V))} (m : Matching p D)
    (h : ∀ e, forced p e → safe p e) : Good p (collect p D) := by
  refine ⟨?_,?_,?_⟩
  · intro y l r
    exact mem_union.mpr (.inl ((mem_base p).mpr ⟨y,l,r,refl p _⟩))
  · intro e he
    rcases mem_union.mp he with hb|ht
    · exact h e ((mem_base p).mp hb)
    · obtain ⟨C,hc,hin⟩ := mem_biUnion.mp ht
      exact ((m.1 C hc).1.2 e hin).1
  · intro e he u
    have push : reach p e (step p u e) := ⟨[u],rfl⟩
    rcases mem_union.mp he with hb|ht
    · exact mem_union.mpr (.inl ((mem_base p).mpr (forced_push p ((mem_base p).mp hb) push)))
    · obtain ⟨C,hc,hin⟩ := mem_biUnion.mp ht
      have h' := (mem_orbit p).mpr push
      rw [((m.1 C hc).1.2 e hin).2] at h'
      exact mem_union.mpr (.inr (mem_biUnion.mpr ⟨C,hc,h'⟩))

end Packing
-- Weights below.

section Weights
variable {A B : Type}

/-- One edge can save fewer states than the smaller of its two projections.
The weight is signed; an empty matching is allowed. -/
def gain (C : Finset (A × B)) : ℤ :=
  ((C.image Prod.fst).card : ℤ) + (C.image Prod.snd).card - C.card

theorem gain_price [Fintype A] [Fintype B] (C : Finset (A × B)) :
    (price C : ℤ) + gain C = (Fintype.card A : ℤ) + Fintype.card B := by
  have l : left C = univ \ C.image Prod.fst := by
    ext x
    simp [left_iff]
  have r : right C = univ \ C.image Prod.snd := by
    ext z
    simp [right_iff]
  have ca := card_sdiff_add_card_eq_card (subset_univ (C.image Prod.fst))
  have cb := card_sdiff_add_card_eq_card (subset_univ (C.image Prod.snd))
  rw [card_univ] at ca cb
  unfold price gain
  rw [l,r]
  omega

theorem gain_add {C K : Finset (A × B)} (apart : Apart C K) :
    gain (C ∪ K) = gain C + gain K := by
  have h : Disjoint C K := by
    rw [Finset.disjoint_left]
    exact fun _ h k => (apart _ h _ k).1 rfl
  have la : Disjoint (C.image Prod.fst) (K.image Prod.fst) := by
    rw [Finset.disjoint_left]
    intro x h k
    obtain ⟨e,he,rfl⟩ := mem_image.mp h
    obtain ⟨f,hf,eq⟩ := mem_image.mp k
    exact (apart _ he _ hf).1 eq.symm
  have rb : Disjoint (C.image Prod.snd) (K.image Prod.snd) := by
    rw [Finset.disjoint_left]
    intro x h k
    obtain ⟨e,he,rfl⟩ := mem_image.mp h
    obtain ⟨f,hf,eq⟩ := mem_image.mp k
    exact (apart _ he _ hf).2 eq.symm
  unfold gain
  rw [image_union,image_union,card_union_of_disjoint h,card_union_of_disjoint la,
    card_union_of_disjoint rb]
  omega

/-- The two projections of an edge are the full component state spaces. -/
theorem component_projection {C : Finset (Pair V)} (edge : Edge p C)
    {e : Pair V} (he : e ∈ C) :
    (∀ x, x ∈ C.image Prod.fst ↔ goes p false e.1 x) ∧
    (∀ z, z ∈ C.image Prod.snd ↔ goes p true e.2 z) := by
  have eq := (edge.2 e he).2
  rw [← eq]
  constructor
  · intro x
    constructor
    · intro h
      obtain ⟨f,hf,rfl⟩ := mem_image.mp h
      exact (projection p ((mem_orbit p).mp hf)).1
    · rintro ⟨w,rfl⟩
      exact mem_image.mpr ⟨_,(mem_orbit p).mpr ⟨w,rfl⟩,by rw [projected]⟩
  · intro z
    constructor
    · intro h
      obtain ⟨f,hf,rfl⟩ := mem_image.mp h
      exact (projection p ((mem_orbit p).mp hf)).2
    · rintro ⟨w,rfl⟩
      exact mem_image.mpr ⟨_,(mem_orbit p).mpr ⟨w,rfl⟩,by rw [projected]⟩

theorem packing_gain {D : Finset (Finset (Pair V))} (m : Matching p D) :
    gain (collect p D) = gain (mandatory p) + ∑ C ∈ D, gain C := by
  induction D using Finset.induction_on with
  | empty => simp [collect]
  | @insert C D hn ih =>
    have old : Matching p D := by
      refine ⟨fun H h => m.1 H (mem_insert_of_mem h),?_⟩
      intro H h K k
      exact m.2 H (mem_insert_of_mem h) K (mem_insert_of_mem k)
    have apart : Apart C (collect p D) := by
      intro e he f hf
      rcases mem_union.mp hf with hb|ht
      · exact (m.1 C (mem_insert_self _ _)).2 e he f hb
      · obtain ⟨K,hK,hf⟩ := mem_biUnion.mp ht
        have ne : C ≠ K := fun eq => hn (eq ▸ hK)
        exact m.2 C (mem_insert_self _ _) K (mem_insert_of_mem hK) ne e he f hf
    have eq : collect p (insert C D) = C ∪ collect p D := by
      simp [collect,biUnion_insert,union_left_comm]
    rw [eq,gain_add apart,ih old,sum_insert hn]
    omega

theorem savings {D : Finset (Finset (Pair V))} (m : Matching p D) :
    (price (collect p D) : ℤ) + (∑ C ∈ D, gain C) = price (mandatory p) := by
  have a := gain_price (collect p D)
  have b := gain_price (mandatory p)
  rw [packing_gain p m] at a
  omega

/-- Main constrained result: exact budget via a maximum-weight matching of
safe sink components of the synchronous product, outside forced projections. -/
theorem matching_budget (trim : Trim p) (sep : Separated p) (rc : recurrent p) (n : ℕ) :
    Feasible p n ↔ (∀ e, forced p e → safe p e) ∧
      ∃ D, Matching p D ∧ (price (mandatory p) : ℤ) ≤ (n : ℤ) + ∑ C ∈ D, gain C := by
  constructor
  · intro feas
    refine ⟨(possible_iff p trim sep).mp ⟨n,feas⟩,?_⟩
    obtain ⟨P,ok,h⟩ := (pair_budget p trim sep n).mp feas
    obtain ⟨S,gs,thin,le⟩ := trim_pairs p ok
    obtain ⟨m,eq⟩ := normal_packs p rc gs (thin_normal p rc gs thin)
    have a := savings p m
    rw [eq] at a
    exact ⟨_,m,by omega⟩
  · rintro ⟨h,D,m,le⟩
    have a := savings p m
    exact (pair_budget p trim sep n).mpr ⟨_,packs_good p m h,by omega⟩

end Weights
end Coupled
end
-- End of definitions.
#print axioms Coupled.left_iff
#print axioms Coupled.right_iff
#print axioms Coupled.slots
#print axioms Coupled.has_slot
#print axioms Coupled.start_slot
#print axioms Coupled.next_slot
#print axioms Coupled.decode_ok
#print axioms Coupled.construct
#print axioms Coupled.mem_pairs
#print axioms Coupled.extract
#print axioms Coupled.realize
#print axioms Coupled.distinct
#print axioms Coupled.lower
#print axioms Coupled.pair_budget
#print axioms Coupled.refl
#print axioms Coupled.trans
#print axioms Coupled.single
#print axioms Coupled.projected
#print axioms Coupled.projection
#print axioms Coupled.forced_push
#print axioms Coupled.forward_closed
#print axioms Coupled.must_pay
#print axioms Coupled.possible_iff
#print axioms Coupled.cut_good
#print axioms Coupled.cut_strict
#print axioms Coupled.left_charge
#print axioms Coupled.right_charge
#print axioms Coupled.no_extra
#print axioms Coupled.trim_pairs
#print axioms Coupled.indispensable
#print axioms Coupled.thin_normal
#print axioms Coupled.sink
#print axioms Coupled.mem_orbit
#print axioms Coupled.mem_base
#print axioms Coupled.edge_of_optional
#print axioms Coupled.member_part
#print axioms Coupled.normal_packs
#print axioms Coupled.packs_good
#print axioms Coupled.gain_price
#print axioms Coupled.gain_add
#print axioms Coupled.component_projection
#print axioms Coupled.packing_gain
#print axioms Coupled.savings
#print axioms Coupled.matching_budget
