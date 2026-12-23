import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith

namespace Budget37
set_option autoImplicit false
noncomputable section
variable {S A R : Type}

/-- S includes the cache. A is the whole batch. The action is fixed before a reply. -/
structure Game (S A R : Type) where
  final : S → Prop
  legal : S → A → Prop
  can : S → A → R → Prop
  update : S → A → R → S
  pay : S → A → R → ℝ

inductive Enough (G : Game S A R) : S → ℝ → Prop where
  | finish {s b} (done : G.final s) (ok : 0 ≤ b) : Enough G s b
  | ask {s b} (a : A) (ok : G.legal s a)
      (next : ∀ r, G.can s a r → Enough G (G.update s a r) (b-G.pay s a r)) :
      Enough G s b

/-- A complete adversarial subcertificate is a lower bound even for fully adaptive trees. -/
theorem lower (G : Game S A R) (v : S → ℝ)
    (leaf : ∀ s, G.final s → v s ≤ 0)
    (step : ∀ s a, G.legal s a →
      ∃ r, G.can s a r ∧ v s ≤ G.pay s a r + v (G.update s a r))
    {s : S} {b : ℝ} (tree : Enough G s b) : v s ≤ b := by
  induction tree with
  | finish h k => exact (leaf _ h).trans k
  | ask a h _ ih =>
    obtain ⟨r,d,e⟩ := step _ a h
    linarith [ih r d]

variable {L : Type}
/-- The tail-maximum feasibility test, without assuming that a single
    path maximizes both cost and the number of rounds. -/
theorem tails (cost : L → ℝ) (depth : L → ℕ) (p b : ℝ) (hp : 0 ≤ p) :
    (∀ l, cost l + p * depth l ≤ b) ↔
    (∀ n : ℕ, ∀ l, n ≤ depth l → cost l + p*n ≤ b) := by
  constructor
  · intro h n l hn
    have u : (n:ℝ) ≤ depth l := by exact_mod_cast hn
    linarith [mul_le_mul_of_nonneg_left u hp, h l]
  · exact fun h l => h (depth l) l le_rfl

/-- Adaptivity cannot separate two worlds on a complete common transcript. -/
theorem ambiguous {X Q : Type} (answer : X → Q → R)
    (good : X → Prop) {x y : X} (yes : good x) (no : ¬ good y)
    (same : ∀ q, answer x q = answer y q) :
    ¬ ∃ judge : (Q → R) → Prop, ∀ w, judge (answer w) ↔ good w := by
  rintro ⟨f,j⟩
  have q := (j x).mpr yes
  rw [show answer x = answer y from funext same] at q
  exact no ((j y).mp q)

theorem quotient {X Y : Type} (P : X → Y) (surj : Function.Surjective P)
    (out : Y → R) (ok : Y → Prop) (k : R) :
    (∃ x, out (P x) = k ∧ ok (P x)) ↔ (∃ y, out y = k ∧ ok y) := by
  constructor
  · rintro ⟨x,a,b⟩
    exact ⟨P x,a,b⟩
  · rintro ⟨y,a,b⟩
    obtain ⟨x,rfl⟩ := surj y
    exact ⟨x,a,b⟩

end
end Budget37
#print axioms Budget37.lower
#print axioms Budget37.tails
#print axioms Budget37.ambiguous
#print axioms Budget37.quotient
