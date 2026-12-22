import Recovery
/-! A certificate for strict interval tests on an arbitrary residual set.
The frontier always denotes an actual remaining target, including
isolated points. No density or connectedness assumption. -/
set_option autoImplicit false
namespace Frontier16
structure Window where
  l : ℝ
  r : ℝ
  cost : ℕ

def covers (S : ℝ → Prop) (xs : List Window) (lo : ℝ) :=
  ∀ t, S t → lo ≤ t → ∃ a ∈ xs, a.l < t ∧ t < a.r

def bill (xs : List Window) := (xs.map Window.cost).sum

theorem remove {S : ℝ → Prop} {l r : List Window} {a : Window} {x z : ℝ}
    (all : covers S (l ++ a :: r) x) (hit : a.l < x ∧ x < a.r)
    (past : a.r ≤ z) :
    covers S (l ++ r) z ∧ bill (l ++ r) + a.cost = bill (l ++ a :: r) := by
  constructor
  · intro t st h
    obtain ⟨b,hb,h'⟩ := all t st (by linarith [hit.2])
    refine ⟨b,?_,h'⟩
    rw [List.mem_append,List.mem_cons] at hb
    rw [List.mem_append]
    rcases hb with u|u|u
    · exact Or.inl u
    · subst b; linarith [h'.2]
    · exact Or.inr u
  · simp [bill];omega

/-- Each entry U c belongs to S. For every admissible test hitting that
entry the right endpoint lies at or before the entry after paying. -/
theorem impossible (S : ℝ → Prop) (U : ℕ → ℝ) (B : ℕ)
    (eligible : Window → Prop)
    (kept : ∀ i ≤ B, S (U i))
    (advance : ∀ i (a : Window), eligible a → i + a.cost ≤ B →
      a.l < U i → U i < a.r → a.r ≤ U (i+a.cost))
    (xs : List Window) (adm : ∀ a ∈ xs, eligible a) (budget : bill xs ≤ B) :
    ¬ covers S xs (U 0) := by
  intro cov
  suffices go : ∀ n, ∀ (ys : List Window), ys.length ≤ n →
    (∀ a ∈ ys, eligible a) → ∀ i : ℕ, i + bill ys ≤ B → covers S ys (U i) → False by
    exact go xs.length xs le_rfl adm 0 (by omega) cov
  intro n
  induction n with
  | zero =>
    intro ys len _ i b c
    obtain ⟨a,h,_⟩ := c _ (kept i (by omega)) le_rfl
    simp [List.eq_nil_of_length_eq_zero (by omega : ys.length = 0)] at h
  | succ n ih =>
    intro ys len valid i b c
    obtain ⟨a,ha,hit⟩ := c _ (kept i (by omega)) le_rfl
    obtain ⟨l,r,e⟩ := List.append_of_mem ha
    have eq : bill (l ++ r) + a.cost = bill ys := by
      rw [e];simp [bill];omega
    have endp := advance i a (valid a ha) (by omega) hit.1 hit.2
    rw [e] at c len valid
    have sh : (l ++ r).length ≤ n := by
      simp only [List.length_append,List.length_cons] at len ⊢
      omega
    refine ih _ sh ?_ (i+a.cost) (by omega) (remove c hit endp).1
    intro w hw
    apply valid
    simp only [List.mem_append,List.mem_cons] at hw ⊢
    tauto

theorem left_closed {S : ℝ → Prop} (jump : ℝ → ℝ)
    (later : ∀ x, x ≤ jump x)
    (first : ∀ x y, S y → x ≤ y → jump x ≤ y)
    {x : ℝ} (hx : S x) : jump x = x := by
  exact le_antisymm (first x x hx le_rfl) (later x)

end Frontier16

#print axioms Frontier16.remove
#print axioms Frontier16.impossible
#print axioms Frontier16.left_closed
