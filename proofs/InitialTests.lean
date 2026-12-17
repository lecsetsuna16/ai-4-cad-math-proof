import Constrained

/-! Round 8. Initial experiments, arbitrary error relations, no rereading.
An old record identifies at most one initial value per branch. Tests are
combined by a Cartesian product, not by a probabilistic assumption. -/
set_option autoImplicit false
noncomputable section
open Finset EditMemory Coupled
open scoped Classical

namespace InitialTests
variable {V : Bool → Type} {Y U Q I D : Type}
variable (p : Problem Bool V Y U Q)
variable (A : I → ∀ b, V b → D → Prop)

/-- Each selected test must be realizable at every real state. -/
def Total : Prop := ∀ i b x, ∃ d, A i b x d

def refine (S : Finset I) : Problem Bool V (Y × (I → D)) U Q where
  possible z := (p.possible z.1).filter fun b =>
    ∀ i ∈ S, A i b (p.initial z.1 b) (z.2 i)
  initial z := p.initial z.1
  edit := p.edit
  task := p.task
  tol := p.tol
  nonneg := p.nonneg

def ambiguous (e : Pair V) : Prop :=
  ∃ y, false ∈ p.possible y ∧ true ∈ p.possible y ∧
    (p.initial y false, p.initial y true) = e

def splitPair (i : I) (e : Pair V) : Prop :=
  ¬∃ d, A i false e.1 d ∧ A i true e.2 d

def splitSome (S : Finset I) (e : Pair V) : Prop :=
  ∃ i ∈ S, splitPair A i e

theorem still_trim (tr : Trim p) (tot : Total A) (S : Finset I) :
    Trim (refine p A S) := by
  intro b x
  obtain ⟨y,w,old,eq⟩ := tr b x
  let z (i : I) := (tot i b (p.initial y b)).choose
  exact ⟨(y,z),w,mem_filter.mpr ⟨old,fun i _ =>
    (tot i b (p.initial y b)).choose_spec⟩,eq⟩

theorem still_sep (sep : Separated p) (S : Finset I) : Separated (refine p A S) := sep

theorem noise_product (tot : Total A) (S : Finset I) (e : Pair V) :
    ambiguous (refine p A S) e ↔ ambiguous p e ∧ ¬splitSome A S e := by
  constructor
  · rintro ⟨⟨y,z⟩,l,r,eq⟩
    obtain ⟨hl,al⟩ := mem_filter.mp l
    obtain ⟨hr,ar⟩ := mem_filter.mp r
    refine ⟨⟨y,hl,hr,eq⟩,?_⟩
    subst e
    rintro ⟨i,hi,h⟩
    exact h ⟨z i, al i hi, ar i hi⟩
  · rintro ⟨⟨y,hl,hr,rfl⟩,h⟩
    have common (i : I) : ∃ d, i ∈ S →
        A i false (p.initial y false) d ∧ A i true (p.initial y true) d := by
      by_cases hi : i ∈ S
      · have yes : ∃ d, A i false (p.initial y false) d ∧
            A i true (p.initial y true) d := by
          by_contra no
          exact h ⟨i,hi,no⟩
        exact ⟨yes.choose,fun _ => yes.choose_spec⟩
      · exact ⟨(tot i false (p.initial y false)).choose,fun v => (hi v).elim⟩
    let z (i : I) := (common i).choose
    exact ⟨(y,z),mem_filter.mpr ⟨hl,fun i hi => ((common i).choose_spec hi).1⟩,
      mem_filter.mpr ⟨hr,fun i hi => ((common i).choose_spec hi).2⟩,rfl⟩

variable [∀ b, Fintype (V b)]

def admissible (M : ℕ) (P : Finset (Pair V)) : Prop :=
  (∀ e ∈ P, safe p e) ∧ (∀ e ∈ P, ∀ u, step p u e ∈ P) ∧ price P ≤ M

def fits (M : ℕ) (H : Finset (Pair V)) : Prop :=
  ∃ P, admissible p M P ∧ H ⊆ P

def base := univ.filter (ambiguous p)
def residual (S : Finset I) := (base p).filter (fun e => ¬splitSome A S e)

theorem initial_budget (tr : Trim p) (sep : Separated p) (tot : Total A)
    (M : ℕ) (S : Finset I) :
    Feasible (refine p A S) M ↔ fits p M (residual p A S) := by
  rw [pair_budget _ (still_trim p A tr tot S) (still_sep p A sep S)]
  constructor
  · rintro ⟨P,⟨req,h,k⟩,c⟩
    refine ⟨P,⟨h,k,c⟩,?_⟩
    intro e he
    obtain ⟨m,ns⟩ := mem_filter.mp he
    obtain ⟨y,l,r,rfl⟩ := (noise_product p A tot S e).mpr ⟨(mem_filter.mp m).2,ns⟩
    exact req y l r
  · rintro ⟨P,⟨h,k,c⟩,inc⟩
    refine ⟨P,⟨?_,h,k⟩,c⟩
    intro y l r
    have a := (noise_product p A tot S _).mp ⟨y,l,r,rfl⟩
    exact inc (mem_filter.mpr ⟨mem_filter.mpr ⟨mem_univ _,a.1⟩,a.2⟩)

theorem downward {M : ℕ} {H J : Finset (Pair V)} (h : fits p M H) (sub : J ⊆ H) :
    fits p M J := by
  obtain ⟨P,h,k⟩ := h
  exact ⟨P,h,sub.trans k⟩

/-- Empty conflicts are intentional: the budget may already be impossible. -/
def obstruction (M : ℕ) (H : Finset (Pair V)) : Prop :=
  H ⊆ base p ∧ ¬ fits p M H ∧ ∀ J, J ⊂ H → fits p M J

theorem extract_min {M : ℕ} {B : Finset (Pair V)} (incl : B ⊆ base p)
    (bad : ¬ fits p M B) : ∃ H ⊆ B, obstruction p M H := by
  let pool := B.powerset.filter fun J => ¬fits p M J
  have m : B ∈ pool := mem_filter.mpr ⟨mem_powerset.mpr (Subset.refl _),bad⟩
  obtain ⟨H,h,best⟩ := exists_min_image pool Finset.card ⟨B,m⟩
  obtain ⟨a,b⟩ := mem_filter.mp h
  have sub := mem_powerset.mp a
  refine ⟨H,sub,sub.trans incl,b,?_⟩
  intro J less
  by_contra none
  have j : J ∈ pool := mem_filter.mpr ⟨mem_powerset.mpr (less.1.trans sub),none⟩
  exact (not_le.mpr (card_lt_card less)) (best J j)

theorem hitting_budget (tr : Trim p) (sep : Separated p) (tot : Total A)
    (M : ℕ) (S : Finset I) :
    Feasible (refine p A S) M ↔
      ∀ H, obstruction p M H → ∃ e ∈ H, splitSome A S e := by
  rw [initial_budget p A tr sep tot]
  constructor
  · intro good H h
    by_contra miss
    exact h.2.1 (downward p good (fun e he => mem_filter.mpr
      ⟨h.1 he,fun yes => miss ⟨e,he,yes⟩⟩))
  · intro hits
    by_contra bad
    obtain ⟨H,sub,h⟩ := extract_min p (filter_subset _ _) bad
    obtain ⟨e,he,yes⟩ := hits H h
    exact (mem_filter.mp (sub he)).2 yes

theorem more_tests (tr : Trim p) (sep : Separated p) (tot : Total A)
    {M L : ℕ} {S T : Finset I} (budget : M ≤ L) (incl : S ⊆ T)
    (ok : Feasible (refine p A S) M) : Feasible (refine p A T) L := by
  rw [initial_budget p A tr sep tot] at ok ⊢
  obtain ⟨P,⟨safe',closed,cost⟩,sub⟩ := ok
  refine ⟨P,⟨safe',closed,cost.trans budget⟩,?_⟩
  intro e he
  obtain ⟨old,notSplit⟩ := mem_filter.mp he
  apply sub
  refine mem_filter.mpr ⟨old,?_⟩
  rintro ⟨i,hi,cut⟩
  exact notSplit ⟨i,incl hi,cut⟩

theorem pair_bound {M : ℕ} {H : Finset (Pair V)} (good : fits p M H) :
    H.card ≤ M := by
  obtain ⟨P,⟨_,_,c⟩,s⟩ := good
  exact (card_le_card s).trans ((Nat.le_add_right _ _).trans c)

theorem obstruction_bound {M : ℕ} {H : Finset (Pair V)} (bad : obstruction p M H) :
    H.card ≤ M+1 := by
  rcases H.eq_empty_or_nonempty with rfl|⟨e,he⟩
  · simp
  have small := bad.2.2 (H.erase e) (erase_ssubset he)
  have size := pair_bound p small
  rw [card_erase_of_mem he] at size
  omega

end InitialTests
end

#print axioms InitialTests.still_trim
#print axioms InitialTests.still_sep
#print axioms InitialTests.noise_product
#print axioms InitialTests.initial_budget
#print axioms InitialTests.downward
#print axioms InitialTests.extract_min
#print axioms InitialTests.hitting_budget
#print axioms InitialTests.more_tests
#print axioms InitialTests.pair_bound
#print axioms InitialTests.obstruction_bound
