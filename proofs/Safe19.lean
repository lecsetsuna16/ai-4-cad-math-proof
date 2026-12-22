import Pack18
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Ring

/- The measured alphabet may be discrete. The pricing theorem concerns one
realizable list of actions, with no assumption on unreported real numbers. -/
namespace Safe19
set_option autoImplicit false
noncomputable section
variable {I A : Type}

theorem mask_majorant (s : Finset I) (w n d g : I → ℝ) (L t : ℝ)
    (pw : ∀ i ∈ s, 0 ≤ w i)
    (pd : 0 < ∑ i ∈ s, w i * d i)
    (pl : 0 ≤ L)
    (valid : 0 ≤ ∑ i ∈ s, w i * g i)
    (cell : ∀ i ∈ s, n i + L * g i ≤ t * d i) :
    (∑ i ∈ s, w i * n i) / (∑ i ∈ s, w i * d i) ≤ t := by
  apply (div_le_iff₀ pd).mpr
  have h : (∑ i ∈ s, w i * n i) + L * (∑ i ∈ s, w i * g i) ≤
      t * (∑ i ∈ s, w i * d i) := by
    rw [Finset.mul_sum, ← Finset.sum_add_distrib, Finset.mul_sum]
    refine Finset.sum_le_sum ?_
    intro i hi
    calc
      _ = w i * (n i + L * g i) := by ring
      _ ≤ w i * (t * d i) := mul_le_mul_of_nonneg_left (cell i hi) (pw i hi)
      _ = _ := by ring
  exact le_trans (le_add_of_nonneg_right (mul_nonneg pl valid)) h

theorem upper_cut {actual anchor report candidate eps : ℝ}
    (safe : actual ≤ anchor) (ha : |report - actual| ≤ eps)
    (hc : |report - candidate| ≤ eps) :
    candidate ≤ anchor + 2 * eps := by
  rw [abs_le] at ha hc
  linarith

theorem high_survivor {f g h y e r : ℝ}
    (fg : f ≤ g) (fh : f ≤ h)
    (lo : f + e - r ≤ y) (hi : y ≤ f + e)
    (small : g - f + (h - f) ≤ 4 * e - 2 * r)
    (removed : e < |y - g|) : |y - h| ≤ e := by
  rw [abs_le]
  have far : g > y + e := by
    by_contra! hn
    apply (not_le_of_gt removed)
    rw [abs_le]
    constructor <;> linarith
  constructor <;> linarith

theorem cheap_survivor {f g y e r : ℝ}
    (fg : f ≤ g) (lo : f + e - r ≤ y) (hi : y ≤ f + e)
    (small : g - f ≤ 2 * e - r) : |y - g| ≤ e := by
  rw [abs_le]
  constructor <;> linarith

theorem path_cost (xs : List A) (f g h y e : A → ℝ) (c : A → ℕ)
    (r : ℝ)
    (ordered : ∀ a ∈ xs, f a ≤ g a ∧ f a ≤ h a)
    (answer : ∀ a ∈ xs, f a + e a - r ≤ y a ∧ y a ≤ f a + e a)
    (sumCap : ∀ a ∈ xs, g a - f a + (h a - f a) ≤ 4 * e a - 2 * r)
    (cheap : ∀ a ∈ xs, c a < 2 → g a - f a + (h a - f a) ≤ 2 * e a - r)
    (rejectG : ¬ ∀ a ∈ xs, |y a - g a| ≤ e a)
    (rejectH : ¬ ∀ a ∈ xs, |y a - h a| ≤ e a) :
    4 ≤ Pack18.price c xs := by
  push_neg at rejectG rejectH
  obtain ⟨a, ha, ga⟩ := rejectG
  obtain ⟨b, hb, hb'⟩ := rejectH
  obtain ⟨fa, fa'⟩ := ordered a ha
  obtain ⟨fb, fb'⟩ := ordered b hb
  obtain ⟨ya, ya'⟩ := answer a ha
  obtain ⟨yb, yb'⟩ := answer b hb
  have ca : 2 ≤ c a := by
    by_contra! h1
    exact (not_le_of_gt ga) (cheap_survivor fa ya ya' (by linarith [cheap a ha h1]))
  have cb : 2 ≤ c b := by
    by_contra! h1
    exact (not_le_of_gt hb') (cheap_survivor fb' yb yb' (by linarith [cheap b hb h1]))
  have ne : a ≠ b := by
    intro h1
    subst b
    exact (not_le_of_gt hb') (high_survivor fa fa' ya ya' (sumCap a ha) ga)
  exact le_trans (Nat.add_le_add ca cb) (Pack18.two c ha hb ne)

theorem nonvacuous {X : Type} (admit : X → Prop) (T : X → ℝ) (L U : ℝ)
    (alive : ∃ x, admit x)
    (promise : ∀ x, admit x → T x ≤ L ∨ U ≤ T x)
    (cover : ∀ x, admit x → T x < U) :
    (∃ x, admit x ∧ T x ≤ L) ∧ (∀ x, admit x → T x ≤ L) := by
  have ok : ∀ x, admit x → T x ≤ L :=
    fun x hx => (promise x hx).resolve_right (not_le_of_gt (cover x hx))
  obtain ⟨x, hx⟩ := alive
  exact ⟨⟨x, hx, ok x hx⟩, ok⟩

end
end Safe19

#print axioms Safe19.mask_majorant
#print axioms Safe19.upper_cut
#print axioms Safe19.high_survivor
#print axioms Safe19.cheap_survivor
#print axioms Safe19.path_cost
#print axioms Safe19.nonvacuous
