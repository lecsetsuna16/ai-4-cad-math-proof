import FiveGlobal
/-! Three logical conclusions and a computational "refine" state.
Everything concerns one fixed observable record and one visible task. -/
set_option autoImplicit false
noncomputable section
namespace Decision15

inductive Status where
 | accept | reject | split | refine
 deriving DecidableEq

def assess (aL aH bL bH t : ℝ) :=
  if t ≤ aL then Status.accept else
  if bH < t then Status.reject else
  if aH < t ∧ t ≤ bL then Status.split else Status.refine

variable {X : Type} {d : X → ℝ} {aL aH bL bH t : ℝ}

/-- aH and bL can be one-sided bounds on two actual feasible objects.
No assumption that every intermediate value occurs. -/
theorem sound (all : ∀ x, aL ≤ d x ∧ d x ≤ bH)
    (near : ∃ x, d x ≤ aH) (far : ∃ x, bL ≤ d x) :
    (assess aL aH bL bH t = .accept → ∀ x, t ≤ d x) ∧
    (assess aL aH bL bH t = .reject → ∀ x, d x < t) ∧
    (assess aL aH bL bH t = .split → ∃ x y, d x < t ∧ t ≤ d y) ∧
    (assess aL aH bL bH t = .refine →
       aL < t ∧ t ≤ bH ∧ ¬(aH < t ∧ t ≤ bL)) := by
  unfold assess
  obtain ⟨x,hx⟩ := near
  obtain ⟨y,hy⟩ := far
  by_cases a : t ≤ aL
  · simp only [if_pos a]
    exact ⟨fun _ z => a.trans (all z).1,by simp⟩
  rw [if_neg a]
  by_cases b : bH < t
  · rw [if_pos b]
    exact ⟨by simp,fun _ z => (all z).2.trans_lt b,by simp⟩
  rw [if_neg b]
  by_cases k : aH < t ∧ t ≤ bL
  · rw [if_pos k]
    exact ⟨by simp,by simp,fun _ => ⟨x,y,hx.trans_lt k.1,k.2.trans hy⟩,by simp⟩
  rw [if_neg k]
  exact ⟨by simp,by simp,by simp,fun _ => ⟨lt_of_not_ge a,le_of_not_gt b,k⟩⟩

theorem equal_min (t b : ℝ) : assess t t b b t = .accept := by simp [assess]

theorem equal_max {x t : ℝ} (a : x < t) : assess x x t t t = .split := by
  simp [assess,not_le_of_gt a,a]

theorem undecided_example :
    assess 0 2 0 2 1 = .refine ∧
    (∃ d : Unit → ℝ, (∀ x, 0 ≤ d x ∧ d x ≤ 2) ∧ ∀ x, 1 ≤ d x) ∧
    (∃ d : Unit → ℝ, (∀ x, 0 ≤ d x ∧ d x ≤ 2) ∧ ∀ x, d x < 1) ∧
    (∃ d : Bool → ℝ, (∀ x, 0 ≤ d x ∧ d x ≤ 2) ∧ d false < 1 ∧ 1 ≤ d true) := by
  refine ⟨by norm_num [assess],⟨fun _ => 1,by norm_num⟩,⟨fun _ => 0,by norm_num⟩,
    ⟨fun i => if i then 1 else 0,?_,by norm_num⟩⟩
  intro i;cases i <;> norm_num

/-- After a new observation a retained witness is needed for the new
record; parent enclosures alone only imply the first conjunct. -/
theorem child {P : X → Prop}
    (all : ∀ x, aL ≤ d x ∧ d x ≤ bH)
    (near : ∃ x, P x ∧ d x ≤ aH) (far : ∃ x, P x ∧ bL ≤ d x)
    (gap : aH < t ∧ t ≤ bL) :
    (∀ x, P x → aL ≤ d x ∧ d x ≤ bH) ∧ ∃ x y, P x ∧ P y ∧ d x < t ∧ t ≤ d y := by
  obtain ⟨x,p,h⟩ := near
  obtain ⟨y,q,k⟩ := far
  exact ⟨fun i _ => all i,⟨x,y,p,q,h.trans_lt gap.1,gap.2.trans k⟩⟩

end Decision15
end

#print axioms Decision15.sound
#print axioms Decision15.equal_min
#print axioms Decision15.equal_max
#print axioms Decision15.undecided_example
#print axioms Decision15.child
