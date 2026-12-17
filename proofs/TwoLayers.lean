import Constrained
/-! Round 8. Two isomorphic layers with the transient layer mapping to
the fixed layer. The graph certificate consists of a Hall obstruction under
all prescribed edges, and a minimum cover for each single missing edge. -/
set_option autoImplicit false
noncomputable section
open Finset Coupled
open scoped Classical
namespace TwoLayers
variable {A B I : Type} [Fintype A] [Fintype B]
variable {n : ℕ} {G P : Finset (A × B)}

theorem projection_counts (P : Finset (A × B)) :
    (left P).card + (P.image Prod.fst).card = Fintype.card A ∧
    (right P).card + (P.image Prod.snd).card = Fintype.card B := by
  have l : left P = univ \ P.image Prod.fst := by ext x; simp [left_iff]
  have r : right P = univ \ P.image Prod.snd := by ext x; simp [right_iff]
  rw [l,r]
  constructor
  · exact (card_sdiff_add_card_eq_card (subset_univ _)).trans card_univ
  · exact (card_sdiff_add_card_eq_card (subset_univ _)).trans card_univ

theorem lower (a : Fintype.card A = n) (P : Finset (A × B)) : n ≤ price P := by
  have ca := (projection_counts P).1
  have size : (P.image Prod.fst).card ≤ P.card := card_image_le
  unfold price
  omega

theorem perfect (a : Fintype.card A = n) (b : Fintype.card B = n) (eq : price P ≤ n) :
    (∀ x : A, ∃ y, (x,y) ∈ P) ∧ Set.InjOn Prod.snd (↑P : Set (A × B)) := by
  obtain ⟨ca,cb⟩ := projection_counts P
  have sa : (P.image Prod.fst).card ≤ P.card := card_image_le
  have sb : (P.image Prod.snd).card ≤ P.card := card_image_le
  unfold price at eq
  constructor
  · intro x
    by_contra miss
    have pos := card_pos.mpr (show (left P).Nonempty from ⟨x,(left_iff P x).mpr miss⟩)
    omega
  · apply card_image_iff.mp
    omega

theorem hall (a : Fintype.card A = n) (b : Fintype.card B = n)
    (s : Finset A) (t : Finset B) (small : t.card < s.card)
    (trap : ∀ e ∈ P, e.1 ∈ s → e.2 ∈ t ∨ ∃ f ∈ P, f.2 = e.2 ∧ f.1 ≠ e.1) :
    n < price P := by
  by_contra! cheap
  obtain ⟨cover,inj⟩ := perfect a b cheap
  let W := P.filter fun e => e.1 ∈ s
  have l : s ⊆ W.image Prod.fst := by
    intro x hx
    obtain ⟨y,hy⟩ := cover x
    exact mem_image.mpr ⟨(x,y),mem_filter.mpr ⟨hy,hx⟩,rfl⟩
  have r : W.image Prod.snd ⊆ t := by
    intro z hz
    obtain ⟨e,he,rfl⟩ := mem_image.mp hz
    obtain ⟨h,k⟩ := mem_filter.mp he
    rcases trap e h k with ok|⟨f,hf,eq,ne⟩
    · exact ok
    · exact (ne (congrArg Prod.fst (inj hf h eq))).elim
  have count := card_le_card r
  rw [card_image_of_injOn (fun x hx y hy eq =>
    inj (mem_filter.mp hx).1 (mem_filter.mp hy).1 eq)] at count
  exact (not_le.mpr small) (((card_le_card l).trans card_image_le).trans count)

theorem add_one (e : A × B) (P : Finset (A × B)) :
    price (insert e P) ≤ price P + 1 := by
  have l : left (insert e P) ⊆ left P := by
    intro x hx
    rw [left_iff] at hx ⊢
    exact fun ⟨y,h⟩ => hx ⟨y,mem_insert_of_mem h⟩
  have r : right (insert e P) ⊆ right P := by
    intro x hx
    rw [right_iff] at hx ⊢
    exact fun ⟨y,h⟩ => hx ⟨y,mem_insert_of_mem h⟩
  have lt := card_le_card l
  have rt := card_le_card r
  have size := card_insert_le e P
  unfold price
  omega

variable (e : I → A × B)
def required (H : Finset I) (P : Finset (A × B)) : Prop := ∀ i ∈ H, e i ∈ P

def charge (H : Finset I) : ℕ := if ∀ i, i ∈ H then 1 else 0

def budget (G : Finset (A × B)) (D U : Finset I) (M : ℕ) : Prop :=
  ∃ L T, L ⊆ G ∧ T ⊆ L ∧ required e D L ∧ required e U T ∧ price L + price T ≤ M

structure Cert (G : Finset (A × B)) (n : ℕ) : Prop where
  leftSize : Fintype.card A = n
  rightSize : Fintype.card B = n
  legal : ∀ i, e i ∈ G
  block : ∃ (s : Finset A) (t : Finset B), t.card < s.card ∧
    ∀ a ∈ G, a.1 ∈ s → a.2 ∈ t ∨ ∃ i, (e i).2 = a.2 ∧ (e i).1 ≠ a.1
  escape : ∀ j, ∃ P ⊆ G, price P ≤ n ∧ ∀ i, i ≠ j → e i ∈ P

theorem locked_lower (c : Cert e G n) (sub : P ⊆ G) (H : Finset I)
    (h : required e H P) : n + charge H ≤ price P := by
  unfold charge
  split
  next all =>
    obtain ⟨s,t,small,trap⟩ := c.block
    apply hall c.leftSize c.rightSize s t small
    intro a ha key
    rcases trap a (sub ha) key with q|⟨i,k⟩
    · exact Or.inl q
    · exact Or.inr ⟨e i,h i (all i),k⟩
  next => simpa using lower c.leftSize P

theorem select_gap [Nonempty I] (D U : Finset I) :
    ∃ j : I, (j ∈ D ∪ U → ∀ i, i ∈ D ∪ U) ∧ (j ∈ U → ∀ i, i ∈ U) := by
  by_cases d : ∀ i, i ∈ D ∪ U
  · by_cases u : ∀ i, i ∈ U
    · exact ⟨Classical.arbitrary _,fun _ => d,fun _ => u⟩
    push Not at u
    obtain ⟨j,h⟩ := u
    exact ⟨j,fun _ => d,fun k => (h k).elim⟩
  · obtain ⟨j,h⟩ := not_forall.mp d
    exact ⟨j,fun k => (h k).elim,fun k => (h (mem_union_right _ k)).elim⟩

def fill (P : Finset (A × B)) (j : I) (H : Finset I) :=
  if j ∈ H then insert (e j) P else P

theorem fill_bound (c : Cert e G n) (sub : P ⊆ G) (cheap : price P ≤ n)
    (j : I) (old : ∀ i, i ≠ j → e i ∈ P) (H : Finset I)
    (gap : j ∈ H → ∀ i, i ∈ H) :
    fill e P j H ⊆ G ∧ required e H (fill e P j H) ∧
      price (fill e P j H) ≤ n + charge H := by
  unfold fill
  split
  next h =>
    refine ⟨insert_subset (c.legal j) sub,?_,?_⟩
    · intro i _
      by_cases eq : i = j
      · rw [eq]; exact mem_insert_self _ _
      · exact mem_insert_of_mem (old i eq)
    · rw [charge,if_pos (gap h)]
      exact (add_one _ _).trans (Nat.add_le_add_right cheap _)
  next h =>
    exact ⟨sub,fun i hi => old i (fun g => h (g ▸ hi)),cheap.trans (Nat.le_add_right _ _)⟩

theorem exact_budget [Nonempty I] (c : Cert e G n) (D U : Finset I) (M : ℕ) :
    budget e G D U M ↔ 2*n + charge (D ∪ U) + charge U ≤ M := by
  constructor
  · rintro ⟨L,T,lg,tl,lo,up,cost⟩
    have l := locked_lower e c lg (D ∪ U)
      (fun i hi => (mem_union.mp hi).elim (lo i) (fun h => tl (up i h)))
    have t := locked_lower e c (tl.trans lg) U up
    omega
  · intro cost
    obtain ⟨j,a,b⟩ := select_gap D U
    obtain ⟨F,fg,small,old⟩ := c.escape j
    obtain ⟨lg,lo,cl⟩ := fill_bound e c fg small j old (D ∪ U) a
    obtain ⟨_,up,cu⟩ := fill_bound e c fg small j old U b
    refine ⟨_,_,lg,?_,fun i h => lo i (mem_union_left _ h),up,by omega⟩
    unfold fill
    split <;> split
    · exact Subset.refl _
    · rename_i hit miss
      exact (miss (mem_union_right _ hit)).elim
    · exact subset_insert _ _
    · exact Subset.refl _

end TwoLayers
end

#print axioms TwoLayers.projection_counts
#print axioms TwoLayers.lower
#print axioms TwoLayers.perfect
#print axioms TwoLayers.hall
#print axioms TwoLayers.add_one
#print axioms TwoLayers.locked_lower
#print axioms TwoLayers.select_gap
#print axioms TwoLayers.fill_bound
#print axioms TwoLayers.exact_budget
