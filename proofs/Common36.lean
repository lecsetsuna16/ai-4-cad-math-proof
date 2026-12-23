import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith
namespace Common36
set_option autoImplicit false
variable {X K J : Type}

/-- The two witnesses sharing a code can have different parameters,
but each must explain every row at its own parameter. -/
theorem shared (low high : X → Prop) (can : X → K → Prop) :
    (∃ answer : K → Bool, ∀ x k, can x k →
         (low x → answer k = true) ∧ (high x → answer k = false)) ↔
    ¬∃ k x y, low x ∧ high y ∧ can x k ∧ can y k := by
  classical
  constructor
  · rintro ⟨f,v⟩ ⟨k,x,y,p,q,a,b⟩
    have bad := ((v x k a).1 p).symm.trans ((v y k b).2 q)
    cases bad
  · intro h
    refine ⟨fun k => if ∃ x, low x ∧ can x k then true else false,?_⟩
    intro x k e
    constructor
    · intro l
      exact if_pos ⟨x,l,e⟩
    · intro r
      apply if_neg
      rintro ⟨y,p,a⟩
      exact h ⟨k,y,x,p,r,a,e⟩

theorem project (P : ℝ → Prop) (I : ℝ → Prop) (bad : J → ℝ → Prop)
    (helly : ∀ s, I s → ((¬ P s) ↔ ∃ j, bad j s)) (side : ℝ → Prop) :
    (∃ s, side s ∧ I s ∧ P s) ↔
    (∃ s, side s ∧ I s ∧ ∀ j, ¬ bad j s) := by
  constructor
  · rintro ⟨s,t,i,u⟩
    exact ⟨s,t,i,fun j h => (helly s i).mpr ⟨j,h⟩ u⟩
  · rintro ⟨s,t,i,u⟩
    refine ⟨s,t,i,?_⟩
    by_contra p
    obtain ⟨j,h⟩ := (helly s i).mp p
    exact u j h

theorem prefix_safe (lo hi : X → Prop) (part full : X → Prop)
    (m : ∀ x, full x → part x)
    (h : ¬((∃ x, lo x ∧ part x) ∧ (∃ y, hi y ∧ part y))) :
    ¬((∃ x, lo x ∧ full x) ∧ (∃ y, hi y ∧ full y)) := by
  rintro ⟨⟨x,a,b⟩,⟨y,c,d⟩⟩
  exact h ⟨⟨x,a,m x b⟩,⟨y,c,m y d⟩⟩

theorem recoverHole (I P : ℝ → Prop) (bad : J → ℝ → Prop)
    (helly : ∀ s, I s → ((¬ P s) ↔ ∃ j, bad j s)) :
    (∃ x z y, x < z ∧ z < y ∧ I z ∧ P x ∧ ¬ P z ∧ P y) ↔
    (∃ j x z y, x < z ∧ z < y ∧ I z ∧ P x ∧ bad j z ∧ P y) := by
  constructor
  · rintro ⟨x,z,y,a,b,d,e,p,q⟩
    obtain ⟨j,v⟩ := (helly z d).mp p
    exact ⟨j,x,z,y,a,b,d,e,v,q⟩
  · rintro ⟨j,x,z,y,a,b,d,e,p,q⟩
    exact ⟨x,z,y,a,b,d,e,(helly z d).mpr ⟨j,p⟩,q⟩
end Common36
#print axioms Common36.shared
#print axioms Common36.project
#print axioms Common36.prefix_safe
#print axioms Common36.recoverHole
