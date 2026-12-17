import Recovery
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Finset.Max
import Mathlib.Data.Fintype.Pigeonhole
import Mathlib.Data.Nat.Factorial.Basic

/-!
# Round 3. Stateful recovery after a lossy conversion
This file imports the scalar recovery lemma from Round 2.
A record y leaves several branches possible. Within a branch it determines
a single register value. All branches see the same edit word. No later
access to the original, a clock, a history tape or new measurements.
Q can be infinite; task outputs and tolerance are real.
-/

set_option autoImplicit false
noncomputable section
open Finset
namespace EditMemory

structure Problem (B : Type) (V : B → Type) (Y U Q : Type) where
  possible : Y → Finset B
  initial : Y → ∀ b, V b
  edit : ∀ b, V b → U → V b
  task : ∀ b, V b → Q → ℝ
  tol : ℝ
  nonneg : 0 ≤ tol

variable {B : Type} {V : B → Type} {Y U Q : Type} {M : Type}
variable (p : Problem B V Y U Q)

/-- A deterministic online program. Its only persistent storage is M. -/
structure Machine (Y U Q M : Type) where
  start : Y → M
  tick : M → U → M
  read : M → Q → ℝ

def Correct (a : Machine Y U Q M) : Prop :=
  ∀ y b, b ∈ p.possible y → ∀ (w : List U) q,
    |a.read (w.foldl a.tick (a.start y)) q -
       p.task b (w.foldl (p.edit b) (p.initial y b)) q| ≤ p.tol

/-- Distinct values in the same branch are separable, perhaps only after further edits. -/
def Separated : Prop :=
  ∀ b (v z : V b), v ≠ z → ∃ (w : List U) (q : Q),
    2*p.tol < |p.task b (w.foldl (p.edit b) v) q -
                p.task b (w.foldl (p.edit b) z) q|

/-- Transitivity of the action on the product, not just separate transitivity.
No one fixed word has to work for all starting tuples. -/
def Joint : Prop :=
  ∀ x z : (∀ b, V b), ∃ w : List U, ∀ b, w.foldl (p.edit b) (x b) = z b

/-- A compatible set of branches for every tuple of values. -/
def Friendly (H : Finset B) : Prop :=
  ∀ b ∈ H, ∀ c ∈ H, b ≠ c → ∀ (v : V b) (z : V c) q,
    |p.task b v q - p.task c z q| ≤ 2*p.tol

def Covers (D : Finset (Finset B)) : Prop :=
  (∀ y, ∃ H ∈ D, p.possible y ⊆ H) ∧ ∀ H ∈ D, Friendly p H

def Bundle (V : B → Type) (D : Finset (Finset B)) :=
  Σ H : D, ∀ b : H.val, V b.val

variable (V) in
def cost [∀ b, Fintype (V b)] (D : Finset (Finset B)) : ℕ :=
  ∑ H ∈ D, ∏ b ∈ H, Fintype.card (V b)

variable (V) in
instance bundleFinite [∀ b, Fintype (V b)] (D : Finset (Finset B)) :
    Fintype (Bundle V D) := by
  classical
  unfold Bundle
  infer_instance

theorem card_bundle [∀ b, Fintype (V b)] (D : Finset (Finset B)) :
    Fintype.card (Bundle V D) = cost V D := by
  classical
  unfold Bundle cost
  rw [Fintype.card_sigma, ← Finset.sum_coe_sort D (fun H => ∏ b ∈ H, Fintype.card (V b))]
  apply Finset.sum_congr rfl
  intro H _
  rw [Fintype.card_pi]
  exact Finset.prod_coe_sort H.val (fun b => Fintype.card (V b))

section Upper
variable {D : Finset (Finset B)}

/-- A scalar reading is possible for every coordinate by the previous round's theorem. -/
theorem read_bundle (ok : ∀ H ∈ D, Friendly p H) :
    ∃ read : Bundle V D → Q → ℝ,
      ∀ (H : D) (x : ∀ b : H.val, V b.val) (b : H.val) q,
        |read ⟨H,x⟩ q - p.task b.val (x b) q| ≤ p.tol := by
  let I := (s : Bundle V D) × (s.1.val × Q)
  let obs (i : I) (z : Bundle V D × Q) := (i.1, i.2.2) = z
  let T (i : I) := p.task i.2.1.val (i.1.2 i.2.1) i.2.2
  have h : Recovery.Achieves obs T p.tol := by
    rw [Recovery.scalar_iff]
    rintro ⟨s,b,q⟩ ⟨t,c,r⟩ y h1 h2
    have e : (s,q) = (t,r) := h1.trans h2.symm
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj e
    by_cases he : b.val = c.val
    · have eq : b = c := Subtype.ext he
      subst c
      rw [sub_self,abs_zero]
      exact mul_nonneg (by norm_num) p.nonneg
    · exact ok s.1.val s.1.property b.val b.property c.val c.property he _ _ q
  obtain ⟨f,hf⟩ := h
  exact ⟨fun s q => f (s,q), fun H x b q => hf ⟨⟨H,x⟩,b,q⟩ _ rfl⟩

def advance (s : Bundle V D) (u : U) : Bundle V D :=
  ⟨s.1, fun b => p.edit b.val (s.2 b) u⟩

theorem run_bundle (H : D) (x : ∀ b : H.val, V b.val) (w : List U) :
    w.foldl (advance p) (⟨H,x⟩ : Bundle V D) =
      ⟨H,fun b => w.foldl (p.edit b.val) (x b)⟩ := by
  induction w generalizing x with
  | nil => rfl
  | cons u w ih => exact ih (fun b => p.edit b.val (x b) u)

/-- Sufficiency does not need joint control or separation. -/
theorem implement (ok : Covers p D) :
    ∃ a : Machine Y U Q (Bundle V D), Correct p a := by
  obtain ⟨f,hf⟩ := read_bundle p ok.2
  let group (y : Y) : D := ⟨(ok.1 y).choose,(ok.1 y).choose_spec.1⟩
  let init (y : Y) : Bundle V D := ⟨group y, fun b => p.initial y b.val⟩
  refine ⟨⟨init,advance p,f⟩, ?_⟩
  intro y b hb w q
  change |f (w.foldl (advance p) (init y)) q - _| ≤ _
  unfold init
  rw [run_bundle]
  exact hf (group y) _ ⟨b,(ok.1 y).choose_spec.2 hb⟩ q

end Upper

section Lower
variable {a : Machine Y U Q M}

def live (a : Machine Y U Q M) (s : M) (b : B) (v : V b) : Prop :=
  ∃ (y : Y) (w : List U), b ∈ p.possible y ∧
    w.foldl a.tick (a.start y) = s ∧
    w.foldl (p.edit b) (p.initial y b) = v

theorem forward {s : M} {b : B} {v : V b} (h : live p a s b v) (w : List U) :
    live p a (w.foldl a.tick s) b (w.foldl (p.edit b) v) := by
  obtain ⟨y,t,hb,rfl,rfl⟩ := h
  exact ⟨y,t++w,hb, List.foldl_append, List.foldl_append⟩

theorem fit_live (ha : Correct p a) {s : M} {b : B} {v : V b} (h : live p a s b v) (q : Q) :
    |a.read s q - p.task b v q| ≤ p.tol := by
  obtain ⟨y,t,hb,rfl,rfl⟩ := h
  exact ha y b hb t q

theorem near_live (ha : Correct p a) {s : M} {b c : B} {v : V b} {z : V c}
    (h : live p a s b v) (g : live p a s c z) (q : Q) :
    |p.task b v q - p.task c z q| ≤ 2*p.tol := by
  obtain ⟨h1,h2⟩ := abs_le.mp (fit_live p ha h q)
  obtain ⟨g1,g2⟩ := abs_le.mp (fit_live p ha g q)
  exact abs_le.mpr ⟨by linarith, by linarith⟩

theorem unique_live (sep : Separated p) (ha : Correct p a) {s : M} {b : B} {v z : V b}
    (h : live p a s b v) (g : live p a s b z) : v = z := by
  by_contra ne
  obtain ⟨w,q,bad⟩ := sep b v z ne
  exact (not_lt_of_ge (near_live p ha (forward p h w) (forward p g w) q)) bad

variable [Fintype B]

def mask (a : Machine Y U Q M) (s : M) : Finset B := by
  classical
  exact univ.filter (fun b => ∃ v, live p a s b v)

theorem mem_mask (s : M) (b : B) :
    b ∈ mask p a s ↔ ∃ v, live p a s b v := by
  classical
  simp [mask]

theorem mask_start (a : Machine Y U Q M) (y : Y) :
    p.possible y ⊆ mask p a (a.start y) := by
  intro b hb
  exact (mem_mask p _ _).mpr ⟨p.initial y b,y,[],hb,rfl,rfl⟩

theorem mask_grows (s : M) (w : List U) : mask p a s ⊆ mask p a (w.foldl a.tick s) := by
  intro b hb
  obtain ⟨v,h⟩ := (mem_mask p _ _).mp hb
  exact (mem_mask p _ _).mpr ⟨_,forward p h w⟩

-- More lower bounds below.

/-- Joint reachability realizes any desired tuple on the current support.
The support can grow because two different histories may enter one memory state. -/
theorem fill (joint : Joint p) (s : M) (z : ∀ b, V b) :
    ∃ t : M, mask p a s ⊆ mask p a t ∧ ∀ b ∈ mask p a s, live p a t b (z b) := by
  classical
  let x (b : B) := if h : b ∈ mask p a s then ((mem_mask p s b).mp h).choose else z b
  obtain ⟨w,hw⟩ := joint x z
  refine ⟨w.foldl a.tick s, mask_grows p s w, ?_⟩
  intro b hb
  have h : live p a s b (x b) := by
    simp only [x,dif_pos hb]
    exact ((mem_mask p s b).mp hb).choose_spec
  rw [← hw b]
  exact forward p h w

variable [∀ b, Nonempty (V b)]

def pad (H : Finset B) (x : ∀ b : H, V b.val) (b : B) : V b := by
  classical
  exact if h : b ∈ H then x ⟨b,h⟩ else Classical.arbitrary (V b)

omit [Fintype B] in
theorem padded {H : Finset B} (x : ∀ b : H, V b.val) (b : B) (h : b ∈ H) :
    pad H x b = x ⟨b,h⟩ := by
  classical
  simp [pad,h]

theorem mask_ok (joint : Joint p) (ha : Correct p a) (s : M) :
    Friendly p (mask p a s) := by
  classical
  intro b hb c hc ne v z q
  let x (i : B) : V i := if e : i = b then e.symm ▸ v
                         else if e : i = c then e.symm ▸ z
                         else Classical.arbitrary (V i)
  obtain ⟨t,_,ht⟩ := fill p (a:=a) joint s x
  have h1 := ht b hb
  have h2 := ht c hc
  have e1 : x b = v := by simp [x]
  have e2 : x c = z := by simp [x,Ne.symm ne]
  rw [e1] at h1
  rw [e2] at h2
  exact near_live p ha h1 h2 q

variable [Fintype M]

/-- Inclusion-maximal memory supports, not arbitrary maximal graph cliques. -/
def tops (a : Machine Y U Q M) : Finset (Finset B) := by
  classical
  exact (univ.image (mask p a)).filter (fun H => ∀ t, H ⊆ mask p a t → mask p a t = H)

omit [∀ b, Nonempty (V b)] in
theorem mem_tops (H : Finset B) :
    H ∈ tops p a ↔ (∃ s, mask p a s = H) ∧ ∀ t, H ⊆ mask p a t → mask p a t = H := by
  classical
  simp [tops]

omit [∀ b, Nonempty (V b)] in
theorem dominated (a : Machine Y U Q M) (s : M) :
    ∃ H ∈ tops p a, mask p a s ⊆ H := by
  classical
  let pool := univ.filter (fun t => mask p a s ⊆ mask p a t)
  have hs : s ∈ pool := by simp [pool]
  obtain ⟨t,ht,best⟩ := Finset.exists_max_image pool (fun t => (mask p a t).card) ⟨s,hs⟩
  have sub : mask p a s ⊆ mask p a t := (Finset.mem_filter.mp ht).2
  refine ⟨mask p a t, (mem_tops p _).mpr ⟨⟨t,rfl⟩,?_⟩, sub⟩
  intro u hu
  have h : u ∈ pool := Finset.mem_filter.mpr ⟨mem_univ _, sub.trans hu⟩
  exact (Finset.eq_of_subset_of_card_le hu (best u h)).symm

theorem tops_cover (joint : Joint p) (ha : Correct p a) : Covers p (tops p a) := by
  constructor
  · intro y
    obtain ⟨H,hH,h⟩ := dominated p a (a.start y)
    exact ⟨H,hH,(mask_start p a y).trans h⟩
  · intro H hH
    obtain ⟨⟨s,rfl⟩,_⟩ := (mem_tops p _).mp hH
    exact mask_ok p joint ha s

theorem realize (joint : Joint p) (e : Bundle V (tops p a)) :
    ∃ t : M, mask p a t = e.1.val ∧ ∀ b : e.1.val, live p a t b.val (e.2 b) := by
  rcases e with ⟨⟨H,hH⟩,x⟩
  obtain ⟨⟨s,rfl⟩,closed⟩ := (mem_tops p _).mp hH
  obtain ⟨t,sub,go⟩ := fill p (a:=a) joint s (pad _ x)
  refine ⟨t,closed t sub,?_⟩
  intro b
  have h := go b.val b.property
  rw [padded x b.val b.property] at h
  exact h

theorem necessary [∀ b, Fintype (V b)] (joint : Joint p) (sep : Separated p)
    (ha : Correct p a) : cost V (tops p a) ≤ Fintype.card M := by
  classical
  let rep (e : Bundle V (tops p a)) : M := (realize p joint e).choose
  have sound (e : Bundle V (tops p a)) :
      mask p a (rep e) = e.1.val ∧ ∀ b : e.1.val, live p a (rep e) b.val (e.2 b) :=
    (realize p joint e).choose_spec
  have inj : Function.Injective rep := by
    rintro ⟨H,x⟩ ⟨K,y⟩ eq
    have h := sound ⟨H,x⟩
    have k := sound ⟨K,y⟩
    rw [eq] at h
    have he : H = K := Subtype.ext (h.1.symm.trans k.1)
    subst K
    have e : x = y := by
      funext b
      exact unique_live p sep ha (h.2 b) (k.2 b)
    rw [e]
  rw [← card_bundle]
  exact Fintype.card_le_of_injective rep inj

end Lower

/-- Includes infeasibility. A budget counts distinguishable persistent states. -/
def Feasible (budget : ℕ) : Prop :=
  ∃ (M : Type) (_inst : Fintype M) (a : Machine Y U Q M),
    Correct p a ∧ Fintype.card M ≤ budget

theorem exact_budget [Fintype B] [∀ b, Nonempty (V b)] [∀ b, Fintype (V b)]
    (joint : Joint p) (sep : Separated p) (budget : ℕ) :
    Feasible p budget ↔ ∃ D : Finset (Finset B), Covers p D ∧ cost V D ≤ budget := by
  constructor
  · rintro ⟨M,i,a,ha,hc⟩
    letI := i
    exact ⟨tops p a, tops_cover p joint ha, (necessary p joint sep ha).trans hc⟩
  · rintro ⟨D,hD,hc⟩
    obtain ⟨a,ha⟩ := implement p hD
    exact ⟨Bundle V D, inferInstance, a, ha, (card_bundle D).le.trans hc⟩

-- End general theorem.

section Loss

/-- A converter can merge records. The ambiguity about branches increases by inclusion. -/
def Coarsens {Z : Type} (f : Y → Finset B) (g : Z → Finset B) : Prop :=
  ∀ y, ∃ z, f y ⊆ g z

theorem coarsens_trans {Z W : Type} {f : Y → Finset B} {g : Z → Finset B}
    {h : W → Finset B} (a : Coarsens f g) (b : Coarsens g h) : Coarsens f h := by
  intro y
  obtain ⟨z,hz⟩ := a y
  obtain ⟨w,hw⟩ := b z
  exact ⟨w,hz.trans hw⟩

/-- Under the hypotheses the specific initial register values no longer
affect the optimal state budget. -/
theorem budget_mono [Fintype B] [∀ b, Nonempty (V b)] [∀ b, Fintype (V b)]
    {Z : Type} (r : Problem B V Z U Q) (j : Joint r) (s : Separated r)
    (coarse : Coarsens p.possible r.possible)
    (agree : ∀ H, Friendly r H → Friendly p H) (n : ℕ) :
    Feasible r n → Feasible p n := by
  intro h
  obtain ⟨D,⟨cov,ok⟩,c⟩ := (exact_budget r j s n).mp h
  have cov' : Covers p D := by
    refine ⟨?_,fun H hm => agree H (ok H hm)⟩
    intro y
    obtain ⟨z,hz⟩ := coarse y
    obtain ⟨H,hm,hsub⟩ := cov z
    exact ⟨H,hm,hz.trans hsub⟩
  obtain ⟨a,ha⟩ := implement p cov'
  exact ⟨Bundle V D, inferInstance, a, ha, (card_bundle D).le.trans c⟩

/-- The feasibility condition can be checked before minimizing the cost. -/
theorem some_budget [Fintype B] [∀ b, Nonempty (V b)] [∀ b, Fintype (V b)]
    (j : Joint p) (s : Separated p) :
    (∃ n, Feasible p n) ↔ ∀ y, Friendly p (p.possible y) := by
  classical
  constructor
  · rintro ⟨n,h⟩ y
    obtain ⟨D,⟨cov,ok⟩,_⟩ := (exact_budget p j s n).mp h
    obtain ⟨H,hH,hsub⟩ := cov y
    exact fun b hb c hc => ok H hH b (hsub hb) c (hsub hc)
  · intro h
    let D := univ.filter (Friendly p)
    refine ⟨cost V D, (exact_budget p j s _).mpr ⟨D,⟨?_,?_⟩, le_rfl⟩⟩
    · intro y
      exact ⟨p.possible y, mem_filter.mpr ⟨mem_univ _,h y⟩, Finset.Subset.refl _⟩
    · exact fun _ hmem => (mem_filter.mp hmem).2

end Loss

section Uniform
variable [Fintype B] {W : Type} [Fintype W] [Nonempty W]
variable (r : Problem B (fun _ => W) Y U Q)

theorem pow_bound (m : ℕ) (hm : 2 ≤ m) (k : ℕ) : k*m ≤ m^k := by
  induction k with
  | zero => simp
  | succ k ih =>
    by_cases hk : k = 0
    · subst k; simp
    · rw [pow_succ]
      have h : k+1 ≤ k*m := by
        have q := Nat.mul_le_mul_left k hm
        omega
      exact Nat.mul_le_mul_right m (h.trans ih)

theorem known_tag (j : Joint r) (s : Separated r)
    (large : 2 ≤ Fintype.card W) (seen : ∀ b, ∃ y, b ∈ r.possible y)
    (single : ∀ y, ∃ b, r.possible y ⊆ {b}) (n : ℕ) :
    Feasible r n ↔ Fintype.card B * Fintype.card W ≤ n := by
  classical
  rw [exact_budget r j s]
  constructor
  · rintro ⟨D,⟨cov,_⟩,costle⟩
    have h : (univ : Finset B) ⊆ D.biUnion id := by
      intro b _
      obtain ⟨y,hy⟩ := seen b
      obtain ⟨H,hH,hi⟩ := cov y
      exact mem_biUnion.mpr ⟨H,hH,hi hy⟩
    have c : Fintype.card B ≤ ∑ H ∈ D, H.card := by
      rw [← card_univ]
      exact (card_le_card h).trans card_biUnion_le
    apply le_trans _ costle
    apply le_trans (Nat.mul_le_mul_right (Fintype.card W) c)
    unfold cost
    rw [Finset.sum_mul]
    apply sum_le_sum
    intro H _
    rw [prod_const]
    exact pow_bound _ large _
  · intro h
    let tag : B → Finset B := fun b => {b}
    refine ⟨univ.image tag, ⟨?_,?_⟩,?_⟩
    · intro y
      obtain ⟨b,hb⟩ := single y
      exact ⟨tag b,mem_image_of_mem _ (mem_univ b),hb⟩
    · intro H hH
      obtain ⟨b,_,rfl⟩ := mem_image.mp hH
      intro i hi k hk hne
      exact False.elim (hne ((mem_singleton.mp hi).trans (mem_singleton.mp hk).symm))
    · have inj : Function.Injective tag := by
        intro b c e
        simpa [tag] using e
      unfold cost
      rw [sum_image inj.injOn]
      simpa [tag] using h

theorem erased_tag (j : Joint r) (s : Separated r)
    (amb : ∃ y, r.possible y = univ) (ok : Friendly r univ) (n : ℕ) :
    Feasible r n ↔ Fintype.card W ^ Fintype.card B ≤ n := by
  classical
  rw [exact_budget r j s]
  constructor
  · rintro ⟨D,⟨cov,_⟩,h⟩
    obtain ⟨y,hy⟩ := amb
    obtain ⟨H,hH,sub⟩ := cov y
    rw [hy] at sub
    have he : H = univ := Subset.antisymm (subset_univ H) sub
    subst H
    have c : (∏ _b ∈ (univ : Finset B), Fintype.card W) ≤ cost (fun _ : B => W) D :=
      Finset.single_le_sum (f:=fun H => ∏ _b ∈ H, Fintype.card W) (fun _ _ => Nat.zero_le _) hH
    simpa using c.trans h
  · intro h
    refine ⟨{univ},⟨fun _ => ⟨univ,mem_singleton_self _,subset_univ _⟩,?_⟩,?_⟩
    · intro H hH
      rw [mem_singleton.mp hH]
      exact ok
    · simpa [cost] using h

end Uniform
-- End uniform results.

namespace Examples
abbrev Level := Fin 4
abbrev Cmd := Bool → Level → Level
abbrev Tagged := Bool × Level

/-- Register maps may depend on the unknown rule. The actual branch is fixed. -/
def withTag (T : Bool → Level → Q → ℝ) (d : ℝ) (hd : 0 ≤ d) :
    Problem Bool (fun _ => Level) Tagged Cmd Q :=
  ⟨fun y => {y.1}, fun y _ => y.2, fun b v u => u b v, T, d, hd⟩

def noTag (T : Bool → Level → Q → ℝ) (d : ℝ) (hd : 0 ≤ d) :
    Problem Bool (fun _ => Level) Level Cmd Q :=
  ⟨fun _ => univ, fun y _ => y, fun b v u => u b v, T, d, hd⟩

theorem two_costs (T : Bool → Level → Q → ℝ) (d : ℝ) (hd : 0 ≤ d)
    (sep : Separated (noTag T d hd)) (ok : Friendly (noTag T d hd) univ) (n : ℕ) :
    (Feasible (withTag T d hd) n ↔ 8 ≤ n) ∧
    (Feasible (noTag T d hd) n ↔ 16 ≤ n) := by
  have j : Joint (noTag T d hd) := by
    intro x z
    exact ⟨[fun b _ => z b], fun _ => rfl⟩
  have j' : Joint (withTag T d hd) := j
  have sep' : Separated (withTag T d hd) := sep
  constructor
  · have seen : ∀ b, ∃ y, b ∈ (withTag T d hd).possible y :=
      fun b => ⟨(b,0), mem_singleton_self _⟩
    have sing : ∀ y, ∃ b, (withTag T d hd).possible y ⊆ {b} :=
      fun y => ⟨y.1,Finset.Subset.refl _⟩
    simpa [Level] using known_tag _ j' sep' (by simp [Level]) seen sing n
  · simpa [Level] using erased_tag _ j sep ⟨0,rfl⟩ ok n

/- Example 1. Two continuous piecewise affine profiles in mm, on [0,3].
The active profile has a peak at its level and the other is flat.
All real abscissae are allowed since the extensions outside the interval
are also within the declared range. -/
def ridge (v : Level) (r : ℝ) : ℝ :=
  10 + (1/10) * max (-1) (1 - 2*|r - (v.val : ℝ)|)

def shape (b : Bool) (v : Level) (q : Bool × ℝ) : ℝ :=
  if q.1 = b then ridge v q.2 else 10

theorem ridge_bound (v : Level) (r : ℝ) : |ridge v r - 10| ≤ 1/10 := by
  have lo := le_max_left (-1:ℝ) (1 - 2*|r - (v.val : ℝ)|)
  have hi : max (-1:ℝ) (1 - 2*|r - (v.val : ℝ)|) ≤ 1 :=
    max_le (by norm_num) (by linarith [abs_nonneg (r - (v.val : ℝ))])
  rw [ridge,abs_le]
  constructor <;> linarith

theorem ridge_nodes (v z : Level) (h : v ≠ z) :
    ridge v v.val = 101/10 ∧ ridge z v.val = 99/10 := by
  have ne : v.val ≠ z.val := fun e => h (Fin.ext e)
  have gap : (1:ℝ) ≤ |(v.val : ℝ) - (z.val : ℝ)| := by
    rcases lt_or_gt_of_ne ne with e | e
    · have e' : (v.val:ℝ) + 1 ≤ (z.val:ℝ) := by exact_mod_cast e
      linarith [neg_le_abs ((v.val:ℝ) - (z.val:ℝ))]
    · have e' : (z.val:ℝ) + 1 ≤ (v.val:ℝ) := by exact_mod_cast e
      linarith [le_abs_self ((v.val:ℝ) - (z.val:ℝ))]
  constructor
  · norm_num [ridge]
  · unfold ridge
    rw [max_eq_left (by linarith)]
    norm_num

theorem shape_sep : Separated (noTag shape (1/20) (by norm_num)) := by
  intro b v z h
  refine ⟨[], (b,(v.val:ℝ)), ?_⟩
  obtain ⟨e,f⟩ := ridge_nodes v z h
  change 2*(1/20:ℝ) < |shape b v (b,v.val) - shape b z (b,v.val)|
  norm_num [shape,e,f]

theorem shape_ok : Friendly (noTag shape (1/20) (by norm_num)) univ := by
  intro b _ c _ ne v z q
  change |shape b v q - shape c z q| ≤ 2*(1/20:ℝ)
  by_cases h : q.1 = b
  · simp only [shape, if_pos h, if_neg (show q.1 ≠ c from h ▸ ne)]
    linarith [ridge_bound v q.2]
  · by_cases k : q.1 = c
    · simp only [shape,if_neg h,if_pos k]
      rw [abs_sub_comm]
      linarith [ridge_bound z q.2]
    · norm_num [shape,h,k]

theorem shape_costs (n : ℕ) :
    (Feasible (withTag shape (1/20) (by norm_num)) n ↔ 8 ≤ n) ∧
    (Feasible (noTag shape (1/20) (by norm_num)) n ↔ 16 ≤ n) :=
  two_costs _ _ _ shape_sep shape_ok n

/- Example 2. Feature count. Different nonzero levels initially agree.
They can only be distinguished using a future edit. -/
def countTask (b : Bool) (v : Level) (q : Bool) : ℝ :=
  if q = b then (if v = 0 then 4 else 0) else 2

theorem count_sep : Separated (noTag countTask 1 (by norm_num)) := by
  intro b v z h
  let u : Cmd := fun _ x => if x = v then 0 else 1
  refine ⟨[u], b, ?_⟩
  change (2:ℝ)*1 < |countTask b (u b v) b - countTask b (u b z) b|
  norm_num [countTask,u,Ne.symm h]

theorem count_ok : Friendly (noTag countTask 1 (by norm_num)) univ := by
  intro b _ c _ ne v z q
  change |countTask b v q - countTask c z q| ≤ (2:ℝ)*1
  cases b <;> cases c <;> cases q <;> simp [countTask] at ne ⊢ <;>
    split <;> norm_num

theorem count_costs (n : ℕ) :
    (Feasible (withTag countTask 1 (by norm_num)) n ↔ 8 ≤ n) ∧
    (Feasible (noTag countTask 1 (by norm_num)) n ↔ 16 ≤ n) :=
  two_costs _ _ _ count_sep count_ok n

-- End examples.

/-- Restrict the same edit commands to act identically on the two registers. -/
def sync : Problem Bool (fun _ => Level) Level (Level → Level) (Bool × ℝ) :=
  ⟨fun _ => univ, fun y _ => y, fun _ v u => u v, shape, 1/20, by norm_num⟩

theorem sync_not_joint : ¬Joint sync := by
  intro h
  obtain ⟨w,hw⟩ := h (fun _ => 0) (fun b => if b then 1 else 0)
  have h0 : w.foldl (fun v (u : Level → Level) => u v) (0 : Level) = 0 := hw false
  have h1 : w.foldl (fun v (u : Level → Level) => u v) (0 : Level) = 1 := hw true
  exact (by decide : (0:Level) ≠ 1) (h0.symm.trans h1)

theorem sync_costs (n : ℕ) : Feasible sync n ↔ 4 ≤ n := by
  constructor
  · rintro ⟨M,i,a,ha,hcard⟩
    letI := i
    have inj : Function.Injective a.start := by
      intro v z e
      by_contra h
      obtain ⟨h1,h2⟩ := ridge_nodes v z h
      have hv := ha v true (mem_univ _) [] (true,v.val)
      have hz := ha z true (mem_univ _) [] (true,v.val)
      simp only [sync,List.foldl_nil,shape,if_true,h1,h2,e,abs_le] at hv hz
      linarith
    simpa [Level] using (Fintype.card_le_of_injective a.start inj).trans hcard
  · intro h
    let a : Machine Level (Level → Level) (Bool × ℝ) Level :=
      ⟨id,fun v u => u v, fun v q => (ridge v q.2 + 10)/2⟩
    refine ⟨Level,inferInstance,a,?_,by simpa [Level] using h⟩
    intro y b _ w q
    let v := w.foldl (fun x (u : Level → Level) => u x) y
    change |(ridge v q.2+10)/2 - shape b v q| ≤ 1/20
    obtain ⟨l,u⟩ := abs_le.mp (ridge_bound v q.2)
    rw [abs_le,shape]
    split <;> constructor <;> linarith

/-- Coarsening can destroy exact feature decisions, even with unbounded storage. -/
theorem count_tight (d : ℝ) (hd : 0 ≤ d) (small : d < 1) (n : ℕ) :
    ¬ Feasible (noTag countTask d hd) n := by
  rintro ⟨M,_,a,h,_⟩
  have hv := h 0 true (mem_univ _) [] true
  have hz := h 0 false (mem_univ _) [] true
  norm_num [noTag,countTask,abs_le] at hv hz
  linarith

/-- One additional binary inspection reveals the branch. No other new data allowed. -/
theorem inspection (n money : ℕ) :
    (Feasible (noTag shape (1/20) (by norm_num)) n ∨
      (1 ≤ money ∧ Feasible (withTag shape (1/20) (by norm_num)) n)) ↔
    16 ≤ n ∨ (8 ≤ n ∧ 1 ≤ money) := by
  rw [(shape_costs n).1, (shape_costs n).2, and_comm]

end Examples

section Static
variable {X R S Z : Type}

/-- Availability of the external query (including, if desired, an entire edit word). -/
def Batch (obs : X → R) (T : X → Q → ℝ) (d : ℝ) : Prop :=
  ∃ f : R → Q → ℝ, ∀ x q, |f (obs x) q - T x q| ≤ d

theorem batch_iff (obs : X → R) (T : X → Q → ℝ) (d : ℝ) :
    Batch obs T d ↔ ∀ x z, obs x = obs z → ∀ q, |T x q - T z q| ≤ 2*d := by
  constructor
  · rintro ⟨f,h⟩ x z e q
    have a := abs_le.mp (h x q)
    rw [e] at a
    have b := abs_le.mp (h z q)
    exact abs_le.mpr ⟨by linarith,by linarith⟩
  · intro h
    let watch (x : X × Q) (y : R × Q) := (obs x.1,x.2) = y
    have ok : Recovery.Achieves watch (fun x => T x.1 x.2) d := by
      rw [Recovery.scalar_iff]
      rintro ⟨x,q⟩ ⟨z,r⟩ y hx hz
      obtain ⟨e,rfl⟩ := Prod.mk.inj (show (obs x,q) = (obs z,r) from hx.trans hz.symm)
      exact h x z e q
    obtain ⟨f,hf⟩ := ok
    exact ⟨fun r q => f (r,q), fun x q => hf (x,q) _ rfl⟩

/-- No assumption that the intermediate decoding is canonical or invertible. -/
theorem pipeline (a : X → R) (b : R → S) (T : X → Q → ℝ)
    (mid : R → Q → ℝ) (e d : ℝ) (h : ∀ x q, |mid (a x) q - T x q| ≤ e)
    (k : Batch b mid d) : Batch (b ∘ a) T (e+d) := by
  obtain ⟨f,hf⟩ := k
  refine ⟨f,?_⟩
  intro x q
  have hx := abs_le.mp (h x q)
  have hy := abs_le.mp (hf (a x) q)
  simp only [Function.comp_apply]
  exact abs_le.mpr ⟨by linarith, by linarith⟩

theorem after_weaker (a : X → R) (b : R → S) (T : X → Q → ℝ)
    (d : ℝ) (h : Batch (b ∘ a) T d) : Batch a T d := by
  obtain ⟨f,hf⟩ := h
  exact ⟨f ∘ b, hf⟩

/-- A pair of tasks can be close even when the representation distinguishes the states. -/
def Agree (T : X → Q → ℝ) (x z : X) : Prop := ∀ q, T x q = T z q

theorem exact_invariant (a : X → R) (T : X → Q → ℝ) :
    Batch a T 0 ↔ ∀ x z, a x = a z → Agree T x z := by
  simp [batch_iff, Agree, sub_eq_zero]

/-- Loss is additive if it is measured as an increase of the same optimal budget
along a fixed chain; this makes no claim about separately optimized local radii. -/
theorem telescope {n₁ n₂ n₃ : ℕ} (h : n₁ ≤ n₂) (k : n₂ ≤ n₃) :
    n₃ - n₁ = (n₂ - n₁) + (n₃ - n₂) := by omega
end Static

-- End static.

namespace Reversible
variable {X : Type}

structure System (X Y U Q : Type) where
  init : Y → Set X
  act : X → U → X
  task : X → Q → ℝ
  d : ℝ

variable (r : System X Y U Q)

def Invertible : Prop :=
  ∀ u, ∃ w : List U, (∀ x, w.foldl r.act (r.act x u) = x) ∧
    ∀ x, r.act (w.foldl r.act x) u = x

def Tracks (a : Machine Y U Q M) : Prop :=
  ∀ y x, x ∈ r.init y → ∀ (w : List U) q,
    |a.read (w.foldl a.tick (a.start y)) q - r.task (w.foldl r.act x) q| ≤ r.d

def Can (n : ℕ) : Prop :=
  ∃ (M : Type) (_inst : Fintype M) (a : Machine Y U Q M), Tracks r a ∧ Fintype.card M ≤ n

def small (H : Set X) : Prop :=
  ∀ x ∈ H, ∀ z ∈ H, ∀ q, |r.task x q - r.task z q| ≤ 2*r.d

def Closed (D : Finset (Set X)) : Prop :=
  (∀ y, ∃ H ∈ D, r.init y ⊆ H) ∧ (∀ H ∈ D, small r H) ∧
  ∀ H ∈ D, ∀ u, (fun x => r.act x u) '' H ∈ D

def block (a : Machine Y U Q M) (s : M) : Set X :=
  {z | ∃ (y : Y) (x : X) (w : List U), x ∈ r.init y ∧
    w.foldl a.tick (a.start y) = s ∧ w.foldl r.act x = z}

variable {a : Machine Y U Q M}

theorem track_block (h : Tracks r a) {s : M} {x : X} (hx : x ∈ block r a s) (q : Q) :
    |a.read s q - r.task x q| ≤ r.d := by
  obtain ⟨y,z,w,hz,rfl,rfl⟩ := hx
  exact h y z hz w q

theorem block_small (h : Tracks r a) (s : M) : small r (block r a s) := by
  intro x hx z hz q
  have h1 := abs_le.mp (track_block r h hx q)
  have h2 := abs_le.mp (track_block r h hz q)
  exact abs_le.mpr ⟨by linarith,by linarith⟩

theorem moves {s : M} {x : X} (h : x ∈ block r a s) (w : List U) :
    w.foldl r.act x ∈ block r a (w.foldl a.tick s) := by
  obtain ⟨y,z,v,hz,rfl,rfl⟩ := h
  exact ⟨y,z,v++w,hz,List.foldl_append,List.foldl_append⟩

def Top (a : Machine Y U Q M) (H : Set X) : Prop :=
  (∃ s, block r a s = H) ∧ ∀ t, H ⊆ block r a t → block r a t = H

theorem bigger [Fintype M] (a : Machine Y U Q M) (s : M) :
    ∃ H, Top r a H ∧ block r a s ⊆ H := by
  classical
  let down (t : M) := univ.filter (fun k => block r a k ⊆ block r a t)
  let pool := univ.filter (fun t => block r a s ⊆ block r a t)
  have h : s ∈ pool := by simp [pool]
  obtain ⟨t,ht,best⟩ := exists_max_image pool (fun t => (down t).card) ⟨s,h⟩
  have hs : block r a s ⊆ block r a t := (mem_filter.mp ht).2
  refine ⟨block r a t,⟨⟨t,rfl⟩,?_⟩,hs⟩
  intro k hk
  have hk' : k ∈ pool := mem_filter.mpr ⟨mem_univ _,hs.trans hk⟩
  have hsub : down t ⊆ down k := by
    intro i hi
    exact mem_filter.mpr ⟨mem_univ _, ((mem_filter.mp hi).2 : block r a i ⊆ _).trans hk⟩
  have eq := eq_of_subset_of_card_le hsub (best k hk')
  have mem : k ∈ down t := by rw [eq]; simp [down]
  exact Set.Subset.antisymm (mem_filter.mp mem).2 hk

/-- Exact images, not just inclusion. The machine itself need not be reversible. -/
theorem top_image (rev : Invertible r) {H : Set X} (h : Top r a H) (u : U) :
    Top r a ((fun x => r.act x u) '' H) := by
  obtain ⟨⟨s,rfl⟩,top⟩ := h
  obtain ⟨w,l,k⟩ := rev u
  have forced : ∀ t, (fun x => r.act x u) '' block r a s ⊆ block r a t →
      block r a t = (fun x => r.act x u) '' block r a s := by
    intro t sub
    have back : block r a s ⊆ block r a (w.foldl a.tick t) := by
      intro x hx
      have q := moves r (sub ⟨x,hx,rfl⟩) w
      rwa [l x] at q
    have eq := top _ back
    refine Set.Subset.antisymm ?_ sub
    intro z hz
    exact ⟨w.foldl r.act z, eq ▸ moves r hz w,k z⟩
  refine ⟨⟨a.tick s u,forced _ ?_⟩,forced⟩
  rintro _ ⟨x,hx,rfl⟩
  exact moves r hx [u]

theorem reduce [Fintype M] (rev : Invertible r) (h : Tracks r a) :
    ∃ D, Closed r D ∧ D.card ≤ Fintype.card M := by
  classical
  let D := (univ.image (block r a)).filter (Top r a)
  have included (H) (t : Top r a H) : H ∈ D := by
    obtain ⟨s,hs⟩ := t.1
    exact mem_filter.mpr ⟨mem_image.mpr ⟨s,mem_univ _,hs⟩,t⟩
  refine ⟨D, ⟨?_,?_,?_⟩, (card_filter_le _ _).trans (card_image_le.trans (by simp))⟩
  · intro y
    obtain ⟨H,top,sub⟩ := bigger r a (a.start y)
    exact ⟨H,included H top,fun x hx => sub ⟨y,x,[],hx,rfl,rfl⟩⟩
  · intro H hH
    obtain ⟨s,rfl⟩ := ((mem_filter.mp hH).2 : Top r a H).1
    exact block_small r h s
  · intro H hH u
    exact included _ (top_image r rev (mem_filter.mp hH).2 u)

theorem build {D : Finset (Set X)} (cl : Closed r D) :
    ∃ a : Machine Y U Q D, Tracks r a := by
  let obs (x : X × Q) (z : D × Q) := x.1 ∈ z.1.val ∧ x.2 = z.2
  have h : Recovery.Achieves obs (fun x => r.task x.1 x.2) r.d := by
    rw [Recovery.scalar_iff]
    rintro ⟨x,q⟩ ⟨z,t⟩ ⟨H,v⟩ ⟨hx,hq⟩ ⟨hz,ht⟩
    change q = v at hq
    change t = v at ht
    subst q
    subst t
    exact cl.2.1 _ H.property x hx z hz v
  obtain ⟨f,hf⟩ := h
  let start (y : Y) : D := ⟨(cl.1 y).choose,(cl.1 y).choose_spec.1⟩
  let tick (s : D) (u : U) : D := ⟨_,cl.2.2 _ s.property u⟩
  have move (w : List U) (s : D) (x : X) (hx : x ∈ s.val) :
      w.foldl r.act x ∈ (w.foldl tick s).val := by
    induction w generalizing s x with
    | nil => exact hx
    | cons u w ih =>
      exact ih (tick s u) (r.act x u) ⟨x,hx,rfl⟩
  refine ⟨⟨start,tick,fun s q => f (s,q)⟩, ?_⟩
  intro y x hx w q
  exact hf (w.foldl r.act x,q) (w.foldl tick (start y),q)
    ⟨move w (start y) x ((cl.1 y).choose_spec.2 hx), rfl⟩

/-- Finite memory over arbitrary, even infinite, spaces and query sets. -/
theorem orbit_budget (rev : Invertible r) (n : ℕ) :
    Can r n ↔ ∃ D, Closed r D ∧ D.card ≤ n := by
  classical
  constructor
  · rintro ⟨M,i,a,h,c⟩
    letI := i
    obtain ⟨D,cl,le⟩ := reduce r rev h
    exact ⟨D,cl,le.trans c⟩
  · rintro ⟨D,cl,le⟩
    obtain ⟨a,h⟩ := build r cl
    exact ⟨D,inferInstance,a,h,by simpa using le⟩

-- End orbit result.

/-- Even an arbitrarily large finite number of states cannot track an arbitrary
real increment indefinitely if the task has range wider than the tolerance band. -/
def shift (T : ℝ → Q → ℝ) (d : ℝ) : System ℝ Unit ℝ Q :=
  ⟨fun _ => {0},fun x u => x+u,T,d⟩

theorem shift_rev (T : ℝ → Q → ℝ) (d : ℝ) : Invertible (shift T d) := by
  intro u
  exact ⟨[-u], by simp [shift], by simp [shift]⟩

theorem shift_all {D : Finset (Set ℝ)}
    (cl : ∀ H ∈ D, ∀ u : ℝ, (fun x => x+u) '' H ∈ D)
    {H : Set ℝ} (mem : H ∈ D) (zero : (0:ℝ) ∈ H) (z : ℝ) : z ∈ H := by
  classical
  let L := Nat.factorial D.card
  let v : ℝ := z/(L:ℝ)
  let f (i : Fin (D.card+1)) : D :=
    ⟨_,cl H mem ((i.val:ℝ)*v)⟩
  obtain ⟨i,j,ne,eq⟩ := Fintype.exists_ne_map_eq_of_card_lt f (by simp)
  have ex : ∃ k : ℕ, 0 < k ∧ k ≤ D.card ∧ ∀ x ∈ H, x+(k:ℝ)*v ∈ H := by
    wlog lt : i.val < j.val generalizing i j
    · exact this j i (Ne.symm ne) eq.symm (by omega)
    refine ⟨j.val-i.val, by omega, by omega, ?_⟩
    intro x hx
    have h : x+(j.val:ℝ)*v ∈ (f j).val := ⟨x,hx,rfl⟩
    rw [← eq] at h
    obtain ⟨y,hy,e⟩ := h
    change y+(i.val:ℝ)*v = x+(j.val:ℝ)*v at e
    rw [Nat.cast_sub lt.le,show x+((j.val:ℝ)-i.val)*v = y by linarith]
    exact hy
  obtain ⟨k,pos,le,next⟩ := ex
  have iter (n : ℕ) : ((↑(k*n):ℝ) * v) ∈ H := by
    induction n with
    | zero => simpa using zero
    | succ n ih =>
      rw [Nat.mul_succ,Nat.cast_add,add_mul]
      exact next _ ih
  have lp : (L:ℝ) ≠ 0 := by
    exact_mod_cast (Nat.factorial_pos D.card).ne'
  obtain ⟨m,hm⟩ := Nat.dvd_factorial pos le
  have eqL : L = k*m := hm
  have h := iter m
  rw [← eqL, show (L:ℝ)*v = z by unfold v; field_simp] at h
  exact h

theorem translation_limit (T : ℝ → Q → ℝ) (d : ℝ) :
    (∃ n, Can (shift T d) n) ↔ ∀ x z q, |T x q - T z q| ≤ 2*d := by
  classical
  constructor
  · rintro ⟨n,h⟩ x z q
    obtain ⟨D,⟨cov,ok,cl⟩,_⟩ := (orbit_budget _ (shift_rev T d) n).mp h
    obtain ⟨H,hH,sub⟩ := cov ()
    have full := shift_all (D:=D) cl hH (sub rfl)
    exact ok H hH x (full x) z (full z) q
  · intro h
    let D : Finset (Set ℝ) := {Set.univ}
    have cc : Closed (shift T d) D := by
      refine ⟨fun _ => ⟨Set.univ,mem_singleton_self _,Set.subset_univ _⟩,?_,?_⟩
      · exact fun _ _ x _ z _ q => h x z q
      · intro H hm u
        have eq : H = Set.univ := mem_singleton.mp hm
        subst H
        apply mem_singleton.mpr
        ext x
        exact ⟨fun _ => Set.mem_univ _,fun _ => ⟨x-u,Set.mem_univ _,sub_add_cancel _ _⟩⟩
    exact ⟨D.card,(orbit_budget _ (shift_rev T d) _).mpr ⟨D,cc,le_rfl⟩⟩

/-- The task is bounded and piecewise affine. Initial state is exactly zero. -/
def clipped (x : ℝ) (_ : Unit) := min 1 (max 0 x)

theorem clipped_limit (d : ℝ) :
    (∃ n, Can (shift clipped d) n) ↔ 1/2 ≤ d := by
  rw [translation_limit]
  constructor
  · intro h
    have gap := h 1 0 ()
    norm_num [clipped] at gap
    linarith
  · intro hd x z _
    have bounds (t : ℝ) : 0 ≤ clipped t () ∧ clipped t () ≤ 1 :=
      ⟨le_min zero_le_one (le_max_left _ _),min_le_left _ _⟩
    have l := bounds x
    have r := bounds z
    rw [abs_le]
    constructor <;> linarith

end Reversible
end EditMemory
end
-- Audit below.
#print axioms EditMemory.card_bundle
#print axioms EditMemory.read_bundle
#print axioms EditMemory.run_bundle
#print axioms EditMemory.implement
#print axioms EditMemory.forward
#print axioms EditMemory.fit_live
#print axioms EditMemory.near_live
#print axioms EditMemory.unique_live
#print axioms EditMemory.mem_mask
#print axioms EditMemory.mask_start
#print axioms EditMemory.mask_grows
#print axioms EditMemory.fill
#print axioms EditMemory.padded
#print axioms EditMemory.mask_ok
#print axioms EditMemory.mem_tops
#print axioms EditMemory.dominated
#print axioms EditMemory.tops_cover
#print axioms EditMemory.realize
#print axioms EditMemory.necessary
#print axioms EditMemory.exact_budget
#print axioms EditMemory.coarsens_trans
#print axioms EditMemory.budget_mono
#print axioms EditMemory.some_budget
#print axioms EditMemory.pow_bound
#print axioms EditMemory.known_tag
#print axioms EditMemory.erased_tag
#print axioms EditMemory.Examples.two_costs
#print axioms EditMemory.Examples.ridge_bound
#print axioms EditMemory.Examples.ridge_nodes
#print axioms EditMemory.Examples.shape_sep
#print axioms EditMemory.Examples.shape_ok
#print axioms EditMemory.Examples.shape_costs
#print axioms EditMemory.Examples.count_sep
#print axioms EditMemory.Examples.count_ok
#print axioms EditMemory.Examples.count_costs
#print axioms EditMemory.Examples.sync_not_joint
#print axioms EditMemory.Examples.sync_costs
#print axioms EditMemory.Examples.count_tight
#print axioms EditMemory.Examples.inspection
#print axioms EditMemory.batch_iff
#print axioms EditMemory.pipeline
#print axioms EditMemory.after_weaker
#print axioms EditMemory.exact_invariant
#print axioms EditMemory.telescope
#print axioms EditMemory.Reversible.track_block
#print axioms EditMemory.Reversible.block_small
#print axioms EditMemory.Reversible.moves
#print axioms EditMemory.Reversible.bigger
#print axioms EditMemory.Reversible.top_image
#print axioms EditMemory.Reversible.reduce
#print axioms EditMemory.Reversible.build
#print axioms EditMemory.Reversible.orbit_budget
#print axioms EditMemory.Reversible.shift_rev
#print axioms EditMemory.Reversible.shift_all
#print axioms EditMemory.Reversible.translation_limit
#print axioms EditMemory.Reversible.clipped_limit
