import Common38

namespace Width38
open Common38
set_option autoImplicit false
variable {X Q R : Type} [DecidableEq X] (r : X → Q → R) (f : X → Bool)
def splits (P : X → Finset Q) (S : Finset X) : Prop :=
  ∃ q, (∀ x ∈ S, q ∈ P x) ∧ varies (fun x => r x q) S

theorem pivot (S : Finset X) (big : 2 < S.card) (mix : varies f S) :
    ∃ z ∈ S, ∀ x ∈ S.erase z, varies f (S.erase x) := by
  classical
  obtain ⟨a,ha,b,hb,h⟩ := mix
  have ab : a ≠ b := fun e => h (congrArg f e)
  by_cases n : varies f (S.erase a)
  · refine ⟨b,hb,?_⟩
    intro x hx
    by_cases e : x = a
    · exact e.symm ▸ n
    exact ⟨a,Finset.mem_erase.mpr ⟨Ne.symm e,ha⟩,b,
      Finset.mem_erase.mpr ⟨Ne.symm (Finset.mem_erase.mp hx).1,hb⟩,h⟩
  · have sb : ¬ S ⊆ ({a,b} : Finset X) := by
      intro sub
      have k := Finset.card_le_card sub
      rw [Finset.card_pair ab] at k
      omega
    obtain ⟨c,hc,hh⟩ := Finset.not_subset.mp sb
    simp at hh
    have same : f c = f b := Classical.byContradiction fun t =>
      n ⟨c,Finset.mem_erase.mpr ⟨hh.1,hc⟩,b,Finset.mem_erase.mpr ⟨Ne.symm ab,hb⟩,t⟩
    refine ⟨a,ha,?_⟩
    intro x hx
    have ax := Ne.symm (Finset.mem_erase.mp hx).1
    by_cases e : x = b
    · subst x
      exact ⟨a,Finset.mem_erase.mpr ⟨ab,ha⟩,c,Finset.mem_erase.mpr ⟨hh.2,hc⟩,
        fun e => h (e.trans same)⟩
    exact ⟨a,Finset.mem_erase.mpr ⟨ax,ha⟩,b,Finset.mem_erase.mpr ⟨Ne.symm e,hb⟩,h⟩

theorem bound (k : ℕ) (P : X → Finset Q) (S : Finset X)
    (cap : ∀ x ∈ S, (P x).card ≤ k) (mix : varies f S)
    (bad : ¬ splits r P S)
    (minimal : ∀ x ∈ S, varies f (S.erase x) → splits r P (S.erase x)) :
    S.card ≤ max 2 (k+1) := by
  classical
  by_cases small : S.card ≤ 2
  · omega
  obtain ⟨z,hz,keep⟩ := pivot f S (by omega) mix
  have choices : ∀ i : ↥(S.erase z), ∃ j : ↥(P z),
      j.val ∉ P i.val ∧ ∀ x ∈ S.erase i.val, j.val ∈ P x := by
    intro i
    obtain ⟨ne,hi⟩ := Finset.mem_erase.mp i.property
    obtain ⟨q,all,xx,hx,yy,hy,dis⟩ := minimal i.val hi (keep i.val i.property)
    refine ⟨⟨q,all z (Finset.mem_erase.mpr ⟨ne.symm,hz⟩)⟩,?_,all⟩
    intro hq
    apply bad
    refine ⟨q,?_,xx,Finset.mem_of_mem_erase hx,yy,Finset.mem_of_mem_erase hy,dis⟩
    intro x h
    by_cases eq : x=i.val
    · exact eq.symm ▸ hq
    exact all x (Finset.mem_erase.mpr ⟨eq,h⟩)
  let w := fun i => Classical.choose (choices i)
  have inj : Function.Injective w := by
    intro i j eq
    apply Subtype.ext
    by_contra e
    have a : (w i).val ∉ P i.val := (Classical.choose_spec (choices i)).1
    rw [eq] at a
    exact a ((Classical.choose_spec (choices j)).2 i.val
      (Finset.mem_erase.mpr ⟨e,Finset.mem_of_mem_erase i.property⟩))
  have h1 := Finset.card_le_card_of_injective inj
  have h2 := Finset.card_erase_add_one hz
  have h3 := cap z hz
  omega

theorem small_groups (k : ℕ) (P : X → Finset Q) (S : Finset X)
    (cap : ∀ x ∈ S, (P x).card ≤ k)
    (ok : ∀ A ⊆ S, A.card ≤ max 2 (k+1) → varies f A → splits r P A) :
    cover r f S (fun x j => j ∈ P x) := by
  classical
  suffices ∀ n : ℕ, ∀ A ⊆ S, A.card ≤ n → varies f A → splits r P A from
    fun A sub v => this A.card A sub le_rfl v
  intro n
  induction n with
  | zero => exact fun A sub eq => ok A sub (by omega)
  | succ n ih =>
    intro A sub hn v
    by_contra bad
    have sm := bound r f k P A (fun x hx => cap x (sub hx)) v bad (by
      intro x hx
      have lt := Finset.card_erase_lt_of_mem hx
      exact ih (A.erase x) (Finset.Subset.trans (Finset.erase_subset x A) sub) (by omega))
    exact bad (ok A sub sm v)
end Width38
#print axioms Width38.pivot
#print axioms Width38.bound
#print axioms Width38.small_groups
