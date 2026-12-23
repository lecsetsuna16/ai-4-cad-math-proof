import First37
import Mathlib.Data.Finset.Card

namespace Common38
set_option autoImplicit false
open First37
variable {X Q R : Type} (r : X → Q → R) (f : X → Bool)
def varies {Y : Type} (g : X → Y) (S : Finset X) : Prop :=
  ∃ x ∈ S, ∃ y ∈ S, g x ≠ g y
def cover (S : Finset X) (P : X → Q → Prop) : Prop :=
  ∀ T ⊆ S, varies f T → ∃ j, (∀ x ∈ T, P x j) ∧ varies (fun x => r x j) T
def used (t : Tree Q R) (x : X) (j : Q) : Prop :=
  j ∈ (walk r x t).1
def correct (S : Finset X) (t : Tree Q R) : Prop :=
  ∀ x ∈ S, (walk r x t).2 = f x

theorem necessity (S : Finset X) (t : Tree Q R) (ok : correct r f S t) :
    cover r f S (used r t) := by
  intro T sub mixed
  induction t generalizing S with
  | answer b =>
    obtain ⟨x,hx,y,hy,ne⟩ := mixed
    exact (ne ((ok x (sub hx)).symm.trans (ok y (sub hy)))).elim
  | ask q k ih =>
    by_cases d : varies (fun x => r x q) T
    · exact ⟨q,fun x _ => by simp [used, walk],d⟩
    obtain ⟨a,ha,_,_,_⟩ := mixed
    have eq : ∀ x ∈ T, r x q = r a q := by
      intro x hx
      exact Classical.byContradiction (fun h => d ⟨x,hx,a,ha,h⟩)
    -- Correctness is only required on the subset which reaches this child.
    have subok : correct r f T (k (r a q)) := by
      intro x hx
      simpa only [walk,eq x hx] using ok x (sub hx)
    obtain ⟨j,incl,v⟩ := ih (r a q) T subok (by exact Finset.Subset.refl T)
    refine ⟨j,?_,v⟩
    intro x hx
    have e := incl x hx
    simp only [used,walk,eq x hx,List.mem_cons]
    exact .inr e

theorem construct (S : Finset X) (P : X → Q → Prop) (h : cover r f S P) :
    ∃ t, correct r f S t ∧ ∀ x ∈ S, ∀ j, used r t x j → P x j := by
  classical
  suffices ∀ n : ℕ, ∀ A : Finset X, A.card ≤ n → A ⊆ S →
      ∃ t, correct r f A t ∧ ∀ x ∈ A, ∀ j, used r t x j → P x j from
    this S.card S le_rfl (Finset.Subset.refl S)
  intro n
  induction n with
  | zero =>
    intro A hn _
    have he : A = ∅ := Finset.card_eq_zero.mp (Nat.eq_zero_of_le_zero hn)
    exact ⟨.answer false,by simp [he,correct],by simp [he]⟩
  | succ n ih =>
    intro A hn hs
    by_cases v : varies f A
    · obtain ⟨j,inc,x,hx,y,hy,d⟩ := h A hs v
      let C := fun a => A.filter (fun z => r z j = a)
      have recu : ∀ a : R, ∃ t, correct r f (C a) t ∧
          ∀ z ∈ C a, ∀ q, used r t z q → P z q := by
        intro a
        have sub : C a ⊆ A := Finset.filter_subset _ _
        have strict : C a ⊂ A := by
          refine ⟨sub,fun eq => d ?_⟩
          exact ((Finset.mem_filter.mp (eq hx)).2).trans (Finset.mem_filter.mp (eq hy)).2.symm
        have lt := Finset.card_lt_card strict
        exact ih (C a) (by omega) (Finset.Subset.trans sub hs)
      let k := fun a => Classical.choose (recu a)
      have spec := fun a => Classical.choose_spec (recu a)
      have mem : ∀ z ∈ A, z ∈ C (r z j) := fun z hz => Finset.mem_filter.mpr ⟨hz,rfl⟩
      refine ⟨.ask j k,fun z hz => (spec (r z j)).1 z (mem z hz),?_⟩
      intro z hz q keep
      simp only [used,walk,List.mem_cons] at keep
      rcases keep with rfl | hj
      · exact inc z hz
      · exact (spec (r z j)).2 z (mem z hz) q hj
    · by_cases ne : A.Nonempty
      · obtain ⟨x,hx⟩ := ne
        refine ⟨.answer (f x),?_,by simp [used,walk]⟩
        intro y hy
        exact Classical.byContradiction (fun d => v ⟨x,hx,y,hy,d⟩)
      · have hh := Finset.not_nonempty_iff_eq_empty.mp ne
        exact ⟨.answer false,by simp [hh,correct],by simp [hh]⟩

theorem equivalence (S : Finset X) (cheap : (Q → Prop) → Prop)
    (down : ∀ a b, (∀ q, a q → b q) → cheap b → cheap a) :
    (∃ t, correct r f S t ∧ ∀ x ∈ S, cheap (used r t x)) ↔
    (∃ P, cover r f S P ∧ ∀ x ∈ S, cheap (P x)) := by
  constructor
  · rintro ⟨t,h,e⟩
    exact ⟨used r t,necessity r f S t h,e⟩
  · rintro ⟨P,h,e⟩
    obtain ⟨t,o,k⟩ := construct r f S P h
    exact ⟨t,o,fun x hx => down _ _ (k x hx) (e x hx)⟩

/-- Bitset deletion invariant, with a domain of query sets at each row.
    For an inside opponent the same complete leaf remains available. -/
def next (S : Finset X) (D : X → (Q → Prop) → Prop) (x : X) (p : Q → Prop) :=
  D x p ∧ ∀ y ∈ S, (∀ j, p j → r x j = r y j) ∨
    ∃ j, p j ∧ r x j ≠ r y j ∧ ∃ q, D y q ∧ q j
theorem keep (S : Finset X) (D : X → (Q → Prop) → Prop) (t : Tree Q R)
    (h : ∀ x ∈ S, D x (used r t x)) :
    ∀ x ∈ S, next r S D x (used r t x) := by
  intro x hx
  refine ⟨h x hx,?_⟩
  intro y hy
  rcases fork r x y t with e | ⟨j,a,b,c⟩
  · exact .inl e
  · exact .inr ⟨j,a,c,used r t y,h y hy,b⟩
end Common38
#print axioms Common38.necessity
#print axioms Common38.construct
#print axioms Common38.equivalence
#print axioms Common38.keep
