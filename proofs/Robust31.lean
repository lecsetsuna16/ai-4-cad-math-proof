import Path31
namespace Robust31
open Path31
set_option autoImplicit false
variable {Q : Type}

/-- A necessary property of any robust strategy: it must also handle an adversary
    choosing the same admissible integer on every repeat of a given address.
    The bit can stand for 'the terminal action equals pass' or 'equals reject'. -/
def must (π : Strategy Q) (allow : Q → ℤ → Prop) (bit : Bool) :=
  ∀ f : Q → ℤ, (∀ q, allow q (f q)) → ∃ qs, Run π f [] qs bit

theorem overlap_obstruction (A B : Q → ℤ → Prop)
    (overlap : ∀ q, ∃ n, A q n ∧ B q n) :
    ¬ ∃ π, must π A true ∧ must π B false := by
  rintro ⟨π,h,k⟩
  let f := fun q => Classical.choose (overlap q)
  have ok : ∀ q, A q (f q) ∧ B q (f q) := fun q => Classical.choose_spec (overlap q)
  obtain ⟨_,a⟩ := h f (fun q => (ok q).1)
  obtain ⟨_,b⟩ := k f (fun q => (ok q).2)
  have z := (deterministic a b).2
  cases z

theorem common_code {l s r t : ℤ}
    (b : r ≤ t) (c : l ≤ r) :
    (∃ j, l ≤ j ∧ j ≤ s ∧ r ≤ j ∧ j ≤ t) ↔ ¬ s < r := by
  constructor
  · rintro ⟨j,_,p,q,_⟩
    omega
  · intro e
    exact ⟨r,c,by omega,le_rfl,b⟩

theorem promised {w l u : ℝ} {code c : ℤ} (h : w ≤ l ∨ u ≤ w)
    (pass : w ≤ l → code ≤ c) (reject : u ≤ w → c < code) :
    (code ≤ c ↔ w ≤ l) ∧ (c < code ↔ u ≤ w) := by
  rcases h with x|y
  · have p := pass x
    exact ⟨⟨fun _ => x,pass⟩,⟨fun r => False.elim ((not_lt.mpr p) r),reject⟩⟩
  · have p := reject y
    exact ⟨⟨fun r => False.elim ((not_lt.mpr r) p),pass⟩,⟨fun _ => y,reject⟩⟩

theorem strict_review {w l c u : ℝ} {r s a b : ℤ}
    (neg : w ≤ l → r ≤ a) (above : c < w → a < r)
    (nonpos : w ≤ c → s ≤ b) (pos : u ≤ w → b < s) :
    (r ≤ a → w ≤ c) ∧ (b < s → c < w) ∧ (a < r → s ≤ b → l < w ∧ w < u) := by
  constructor
  · exact fun p => le_of_not_gt (fun h => (not_lt.mpr p) (above h))
  constructor
  · exact fun p => lt_of_not_ge (fun h => (not_lt.mpr (nonpos h)) p)
  · exact fun p q => ⟨lt_of_not_ge (fun h => (not_lt.mpr (neg h)) p),
      lt_of_not_ge (fun h => (not_lt.mpr q) (pos h))⟩

end Robust31
#print axioms Robust31.overlap_obstruction
#print axioms Robust31.common_code
#print axioms Robust31.promised
#print axioms Robust31.strict_review
