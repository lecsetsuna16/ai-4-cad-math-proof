import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith

namespace Cost34
set_option autoImplicit false
/-- Independent residual choices, one fixed source for the complete prefix. -/
theorem no_two {X I A : Type} (can : X → I → A → Prop) (lo hi : X → Prop)
    (adversary : ∀ p, ∃ r, ∀ q, ∃ x y k, lo x ∧ hi y ∧ can x p r ∧ can y p r ∧
      can x q k ∧ can y q k) (first : I) (second : A → I) (answer : A → A → Bool) :
    ¬ ∀ x r k, can x first r → can x (second r) k →
      (lo x → answer r k = true) ∧ (hi x → answer r k = false) := by
  intro good
  obtain ⟨r,H⟩ := adversary first
  obtain ⟨x,y,k,p,q,a,b,c,d⟩ := H (second r)
  have bad := ((good x r k a c).1 p).symm.trans ((good y r k b d).2 q)
  cases bad

theorem hard {y a b : ℝ} (p q : Prop) (valid : p ∨ q)
    (hp : p → y ≤ a) (hq : q → b ≤ y) (gap : a < b) : (y ≤ a ↔ p) ∧ (b ≤ y ↔ q) := by
  constructor
  · exact ⟨fun h => valid.resolve_right (fun e => (not_le.mpr gap) ((hq e).trans h)),hp⟩
  · exact ⟨fun h => valid.resolve_left (fun e => (not_le.mpr gap) (h.trans (hp e))),hq⟩

theorem review {y s a b t l u : ℝ}
    (low : s ≤ a → y ≤ l) (high : b ≤ s → u < y)
    (yes : s ≤ t → y ≤ u) (no : t < s → l < y) :
    (y ≤ l → s ≤ t) ∧ (u < y → t < s) ∧ (l < y → y ≤ u → a < s ∧ s < b) := by
  exact ⟨fun h => not_lt.mp (fun j => not_lt.mpr h (no j)),
    fun h => not_le.mp (fun j => not_le.mpr h (yes j)),
    fun h k => ⟨not_le.mp (fun j => not_le.mpr h (low j)),
      not_le.mp (fun j => not_lt.mpr k (high j))⟩⟩

theorem clash {d a b h x y : ℝ}
    (prior : x + y ≤ h) (left : a - d ≤ x) (right : b - d ≤ y)
    (incompatible : h + 2*d < a+b) : False := by linarith
end Cost34
#print axioms Cost34.no_two
#print axioms Cost34.hard
#print axioms Cost34.review
#print axioms Cost34.clash
