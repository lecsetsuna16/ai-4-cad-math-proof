import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

namespace Safe46
set_option autoImplicit false

/-- At a fixed total message, selection of one common action is exact.
    This lemma does not claim executable choice. -/
theorem selector {X R A : Type} (possible : X → R → Prop) (allowed : X → A → Prop) :
    (∃ get : R → A, ∀ x r, possible x r → allowed x (get r)) ↔
    (∀ r, ∃ a, ∀ x, possible x r → allowed x a) := by
  constructor
  · rintro ⟨f,h⟩ r
    exact ⟨f r,fun x => h x r⟩
  · intro h
    exact ⟨fun r => Classical.choose (h r),fun x r => Classical.choose_spec (h r) x⟩

theorem refine {X R S : Type} (coarse : X → R) (fine : X → S) [Nonempty R] :
    (∃ g : S → R, ∀ x, g (fine x) = coarse x) ↔
    (∀ x y, fine x = fine y → coarse x = coarse y) := by
  constructor
  · rintro ⟨g,h⟩ x y eq
    exact (h x).symm.trans ((congrArg g eq).trans (h y))
  · intro h
    classical
    let g := fun s => if p : ∃ x, fine x = s then coarse (Classical.choose p)
                     else Classical.choice (inferInstance : Nonempty R)
    refine ⟨g, ?_⟩
    intro x
    have p : ∃ y, fine y = fine x := ⟨x,rfl⟩
    dsimp [g]
    rw [dif_pos p]
    exact h _ _ (Classical.choose_spec p)

theorem shrink (M w w0 h e : ℝ)
    (hh : |M| ≤ h*w) (hp : 0 < h) (ha : 0 < w0) (he : 0 < e) (hle : e < 1) :
    |(1-e)*M| < h*((1-e)*w+e*w0) := by
  rw [abs_mul,abs_of_pos (sub_pos.mpr hle)]
  have a := mul_le_mul_of_nonneg_left hh (sub_nonneg.mpr hle.le)
  have b : 0 < h*(e*w0) := mul_pos hp (mul_pos he ha)
  linarith only [a,b]

/-- Rationalised tangent error for sqrt (1+x^2). -/
theorem gapIdentity (x y X Y : ℝ) (hx : X^2=1+x^2) (hy : Y^2=1+y^2) :
    (X*Y-1-x*y)*(X*Y+1+x*y)=(x-y)^2 := by
  calc
    _ = X^2*Y^2-(1+x*y)^2 := by ring
    _ = _ := by rw [hx,hy];ring

/-- The negative gap at a hidden spot dominates the positive gap on the
    retained row. u,v are the respective tangent remainders. -/
theorem costGap (u v A B d e m t : ℝ)
    (hd : 0 < d) (he : 0 < e) (hg : 0 ≤ t)
    (hu : u*d=t) (hv : v*e=m*t) (h : B*m*d ≤ A*e) : B*v ≤ A*u := by
  apply le_of_mul_le_mul_right _ (mul_pos hd he)
  calc
    _ = B*(v*e)*d := by ring
    _ = B*m*d*t := by rw [hv];ring
    _ ≤ A*e*t := mul_le_mul_of_nonneg_right h hg
    _ = A*u*(d*e) := by rw [← hu];ring

/-- At the chosen slope ratio, the two tangent linear terms cancel. -/
theorem slopeMaximum (x y X Y U V A B H J p q : ℝ)
    (h2 : H=A*p) (h3 : J=B*q)
    (h4 : B*(U-V-q*(x-y)) ≤ A*(X-Y-p*(x-y))) :
    -A*X+B*U+(H-J)*x ≤ -A*Y+B*V+(H-J)*y := by
  rw [h2,h3]
  linarith

theorem align (x X a b c : ℝ) (hx : X^2=1+x^2)
    (h : a=c*X) (j : b=c*x) : -a*X+b*x = -c := by
  rw [h,j]
  calc
    _ = c*(x^2-X^2) := by ring
    _ = _ := by rw [hx];ring

theorem strictCut {X I : Type} (pass : X → I → Prop) (bad : X → Prop)
    (S : I → Prop) :
    (∀ z, (∀ i, S i → pass z i) → ¬bad z) ↔
    (∀ z, bad z → ∃ i, S i ∧ ¬pass z i) := by
  constructor
  · intro h z b
    by_contra! n
    exact h z n b
  · intro h z p b
    obtain ⟨i,a,w⟩ := h z b
    exact w (p i a)
end Safe46
#print axioms Safe46.selector
#print axioms Safe46.refine
#print axioms Safe46.shrink
#print axioms Safe46.gapIdentity
#print axioms Safe46.costGap
#print axioms Safe46.slopeMaximum
#print axioms Safe46.align
#print axioms Safe46.strictCut
