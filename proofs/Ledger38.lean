import First37
namespace Ledger38
open First37
set_option autoImplicit false
variable {X Q R : Type} (r : X → Q → R) (label : X → Bool)
def rival (x : X) (s : List Q) : Prop :=
  ∃ y, label y ≠ label x ∧ agree r x y s

/-- Different fee components may have different witnesses on the SAME path.
    The tree need only be correct at legal answers, not necessarily classify
    every source if a third outcome is permitted elsewhere. -/
theorem joint (x : X) (a b : List Q → Nat) (m n : Nat)
    (left : ∀ s, a s < m → rival r label x s)
    (right : ∀ s, b s < n → rival r label x s)
    (s : List Q) (safe : proofAt r label x s) :
    m ≤ a s ∧ n ≤ b s := by
  have no : ¬ rival r label x s := by
    rintro ⟨y,h,e⟩
    exact h (safe y e)
  exact ⟨Nat.le_of_not_lt (fun h => no (left s h)),
         Nat.le_of_not_lt (fun h => no (right s h))⟩

theorem adaptive (x : X) (a b : List Q → Nat) (m n : Nat)
    (left : ∀ s, a s < m → rival r label x s)
    (right : ∀ s, b s < n → rival r label x s)
    (t : Tree Q R) (ok : ∀ y, (walk r y t).2 = label y) :
    m ≤ a (walk r x t).1 ∧ n ≤ b (walk r x t).1 :=
  joint r label x a b m n left right _ (leafProof r label t ok x)
end Ledger38
#print axioms Ledger38.joint
#print axioms Ledger38.adaptive
