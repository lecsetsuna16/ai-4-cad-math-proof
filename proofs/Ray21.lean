import Mathlib.Data.Real.Archimedean
import Mathlib.Data.Finset.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/- Only abstract implications. No floating optimization or input geometry is trusted here. -/
namespace Ray21
set_option autoImplicit false
noncomputable section

theorem segment_le {x y a b u v : ℝ} (ha : 0 < a) (hb : 0 < b)
    (hu : 0 ≤ u) (hv : 0 ≤ v) (hp : 0 < u*a+v*b) (h : x/a ≤ y/b) :
    x/a ≤ (u*x+v*y)/(u*a+v*b) ∧ (u*x+v*y)/(u*a+v*b) ≤ y/b := by
  have c := (div_le_div_iff₀ ha hb).mp h
  constructor
  · apply (div_le_div_iff₀ ha hp).mpr
    nlinarith only [mul_le_mul_of_nonneg_left c hv]
  · apply (div_le_div_iff₀ hp hb).mpr
    nlinarith only [mul_le_mul_of_nonneg_left c hu]

theorem same_bucket (r : ℝ → ℤ) (hm : Monotone r)
    {x y z : ℝ} (hx : x ≤ y) (hy : y ≤ z) (e : r x = r z) :
    r y = r x := le_antisymm ((hm hy).trans_eq e.symm) (hm hx)

theorem clear_tail {f : ℝ → ℤ} (hf : Monotone f)
    {s g b t : ℝ} (hs : s ≤ g) (ht : b ≤ t) (test : f g < f b) :
    f s ≠ f t := ne_of_lt (lt_of_le_of_lt (hf hs) (lt_of_lt_of_le test (hf ht)))

variable {Q I : Type} [LinearOrder I]
-- E q t includes equality to the anchor reply. Bad may include the allowed interval.
theorem common_escape (S : Finset Q) (E : Q → I → Prop) (Bad : I → Prop)
    (initial : ∃ t, Bad t)
    (down : ∀ q x y, Bad x → x ≤ y → E q y → E q x)
    (separate : ∀ q ∈ S, ∃ t, Bad t ∧ E q t) :
    ∃ t, Bad t ∧ ∀ q ∈ S, E q t := by
  classical
  induction S using Finset.induction_on with
  | empty =>
    obtain ⟨x,hx⟩ := initial
    exact ⟨x,hx,by simp⟩
  | @insert q T nq ih =>
    obtain ⟨x,bx,ex⟩ := separate q (by simp)
    obtain ⟨y,by',ey⟩ := ih (fun j hj => separate j (Finset.mem_insert_of_mem hj))
    rcases le_total x y with a|a
    · refine ⟨x,bx,?_⟩
      intro j hj
      rcases Finset.mem_insert.mp hj with e|m
      · exact e.symm ▸ ex
      · exact down j x y bx a (ey j m)
    · refine ⟨y,by',?_⟩
      intro j hj
      rcases Finset.mem_insert.mp hj with e|m
      · subst j
        exact down q y x by' a ex
      · exact ey j m

theorem ray_criterion (S : Finset Q) (E : Q → I → Prop) (Bad : I → Prop)
    (initial : ∃ t, Bad t)
    (down : ∀ q x y, Bad x → x ≤ y → E q y → E q x) :
    (¬ ∃ t, Bad t ∧ ∀ q ∈ S, E q t) ↔
    ∃ q ∈ S, ¬ ∃ t, Bad t ∧ E q t := by
  constructor
  · intro h
    by_contra! z
    exact h (common_escape S E Bad initial down z)
  · rintro ⟨q,hq,no⟩ ⟨t,bt,e⟩
    exact no ⟨t,bt,e q hq⟩

theorem finite_separation {X : Type} (s : Finset Q)
    (answer : X → Bool) (r : X → Q → I) :
    (∀ x y, (∀ i ∈ s, r x i = r y i) → answer x = answer y) ↔
    ∀ x y, answer x ≠ answer y → ∃ i ∈ s, r x i ≠ r y i := by
  constructor
  · intro h x y n
    by_contra! bad
    exact n (h x y bad)
  · intro h x y same
    by_contra n
    obtain ⟨i,hi,no⟩ := h x y n
    exact no (same i hi)

end
end Ray21

#print axioms Ray21.segment_le
#print axioms Ray21.same_bucket
#print axioms Ray21.clear_tail
#print axioms Ray21.common_escape
#print axioms Ray21.ray_criterion
#print axioms Ray21.finite_separation
