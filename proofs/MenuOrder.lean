import InitialTests
/-! The comparison order for a fixed menu of probes. No optimization oracle.
A separating price system uses only the positive prices 1 and |I|+1. -/
set_option autoImplicit false
noncomputable section
open Finset EditMemory Coupled InitialTests
open scoped Classical

namespace MenuOrder
variable {I : Type} [Fintype I]

def hits (F : Set (Finset I)) (S : Finset I) : Prop :=
  ∀ J ∈ F, ∃ i ∈ S, i ∈ J

def impliesMenu (F G : Set (Finset I)) : Prop :=
  ∀ J ∈ F, ∃ K ∈ G, K ⊆ J

def noDearer (F G : Set (Finset I)) : Prop :=
  ∀ c : I → ℕ, (∀ i, 0 < c i) → ∀ S, hits G S →
    ∃ T, hits F T ∧ (∑ i ∈ T, c i) ≤ ∑ i ∈ S, c i

variable {F G : Set (Finset I)}

omit [Fintype I] in
theorem same_choice (rel : impliesMenu F G) {S : Finset I} (good : hits G S) :
    hits F S := by
  intro J j
  obtain ⟨K,k,sub⟩ := rel J j
  obtain ⟨i,hi,mem⟩ := good K k
  exact ⟨i,hi,sub mem⟩

theorem separated_prices (J : Finset I) (j : J ∈ F)
    (missing : ¬∃ K ∈ G, K ⊆ J) :
    ∃ (c : I → ℕ) (S : Finset I), (∀ i, c i = 1 ∨ c i = Fintype.card I + 1) ∧
      hits G S ∧ (∀ T, hits F T → (∑ i ∈ S, c i) < ∑ i ∈ T, c i) := by
  let S := univ \ J
  let c := fun i => if i ∈ J then Fintype.card I + 1 else 1
  refine ⟨c,S,fun i => ?_,?_,?_⟩
  · unfold c
    split <;> simp
  · intro K k
    by_contra none
    apply missing
    refine ⟨K,k,?_⟩
    intro i hi
    by_contra no
    exact none ⟨i,mem_sdiff.mpr ⟨mem_univ i,no⟩,hi⟩
  · intro T h
    obtain ⟨i,hi,good⟩ := h J j
    have small : (∑ x ∈ S, c x) ≤ Fintype.card I := by
      calc
        _ = ∑ _x ∈ S, (1:ℕ) := sum_congr rfl
          (fun x hx => if_neg (mem_sdiff.mp hx).2)
        _ = S.card := by simp
        _ ≤ _ := card_le_univ _
    have big : c i ≤ ∑ x ∈ T, c x :=
      single_le_sum (f := c) (fun _ _ => Nat.zero_le _) hi
    have val : c i = Fintype.card I + 1 := if_pos good
    omega

theorem price_iff : noDearer F G ↔ impliesMenu F G := by
  constructor
  · intro cheap J j
    by_contra missing
    obtain ⟨c,S,range,good,large⟩ := separated_prices J j missing
    have pos (i : I) : 0 < c i := by
      rcases range i with h|h <;> rw [h] <;> omega
    obtain ⟨T,hit,le⟩ := cheap c pos S good
    exact (not_le.mpr (large T hit)) le
  · exact fun rel _ _ S h => ⟨S,same_choice rel h,le_rfl⟩

section Interface
variable {V : Bool → Type} [∀ b, Fintype (V b)] {Y U Q D : Type}
variable (p : Problem Bool V Y U Q) (A : I → ∀ b, V b → D → Prop)

def obligations (M : ℕ) : Set (Finset I) :=
  {J | ∃ H, obstruction p M H ∧ J = univ.filter (fun i => ∃ e ∈ H, splitPair A i e)}

theorem interface_iff (tr : Trim p) (sep : Separated p) (tot : Total A)
    (M : ℕ) (S : Finset I) :
    Feasible (refine p A S) M ↔ hits (obligations p A M) S := by
  rw [hitting_budget p A tr sep tot]
  constructor
  · rintro h J ⟨H,obs,rfl⟩
    obtain ⟨e,he,i,hi,split⟩ := h H obs
    exact ⟨i,hi,mem_filter.mpr ⟨mem_univ _,e,he,split⟩⟩
  · intro h H obs
    obtain ⟨i,hi,hit⟩ := h _ ⟨H,obs,rfl⟩
    obtain ⟨e,he,split⟩ := (mem_filter.mp hit).2
    exact ⟨e,he,i,hi,split⟩
end Interface
end MenuOrder
end

#print axioms MenuOrder.same_choice
#print axioms MenuOrder.separated_prices
#print axioms MenuOrder.price_iff
#print axioms MenuOrder.interface_iff
