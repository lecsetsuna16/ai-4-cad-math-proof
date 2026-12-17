import ProbeDesign
/-! The limiting lower-bound certificate. A private perturbation of size
r+o(1) changes incomplete samples by at most w_i times its size.
This file starts from the explicit finite limiting-witness hypothesis. -/
set_option autoImplicit false
noncomputable section
open Finset CutShell ProbeDesign
open scoped Classical
namespace DecisiveProbes
variable {I : Type} {h r L H : ℝ}

def Limiting (w Z : I → ℝ) (a h r : ℝ) :=
  ∀ e : ℝ, 0 < e → ∃ i, r < w i*r+e ∧
    (w i = 1 → r < |depth h a (Z i)-depth h (a+r) (Z i)|+e)

theorem necessary [Fintype I] {w Z : I → ℝ} (unit : ∀ i, w i ≤ 1)
    (pos : 0 < r) {a : ℝ} (lim : Limiting w Z a h r) :
    ∃ i, w i = 1 ∧ ((Z i-h ≤ a ∧ a ≤ Z i-r) ∨ (Z i ≤ a ∧ a ≤ Z i+h-r)) := by
  let gain (i : I) := if w i = 1 then |depth h a (Z i)-depth h (a+r) (Z i)| else w i*r
  obtain ⟨v,_⟩ := lim 1 (by norm_num)
  obtain ⟨j,_,best⟩ := exists_max_image univ gain ⟨v,mem_univ _⟩
  have big : r ≤ gain j := by
    by_contra! small
    obtain ⟨i,t,b⟩ := lim (r-gain j) (by linarith)
    have le := best i (mem_univ i)
    have grow : gain j < gain i := by
      by_cases e : w i = 1
      · rw [show gain i = |depth h a (Z i)-depth h (a+r) (Z i)| by simp [gain,e]]
        linarith [b e]
      · rw [show gain i = w i*r by simp [gain,e]]
        linarith
    exact (not_le_of_gt grow) le
  unfold gain at big
  by_cases e : w j = 1
  · rw [if_pos e] at big
    exact ⟨j,e,equality_flank pos big⟩
  · rw [if_neg e] at big
    nlinarith [lt_of_le_of_ne (unit j) e]

theorem one_landmark (z : ℝ) (pos : 0 < r) (range : L+r ≤ H)
    (all : ∀ a, L ≤ a → a+r ≤ H →
      (z-h ≤ a ∧ a ≤ z-r) ∨ (z ≤ a ∧ a ≤ z+h-r)) :
    H-L ≤ h := by
  have l := all L le_rfl range
  have u := all (H-r) (by linarith) (by linarith)
  rcases l with hl|hl <;> rcases u with hu|hu
  · linarith
  · rcases all (z-r/2) (by linarith) (by linarith) with bad|bad <;> linarith
  · linarith
  · linarith

theorem need_two [Fintype I] {w Z : I → ℝ} (unit : ∀ i, w i ≤ 1)
    (pos : 0 < r) (range : L+r ≤ H) (narrow : h < H-L)
    (lim : ∀ a, L ≤ a → a+r ≤ H → Limiting w Z a h r) :
    ∃ i j, i ≠ j ∧ w i = 1 ∧ w j = 1 := by
  obtain ⟨i,e,_⟩ := necessary unit pos (lim L le_rfl range)
  by_contra none
  apply (not_le.mpr narrow)
  apply one_landmark (Z i) pos range
  intro t l u
  obtain ⟨j,k,cover⟩ := necessary unit pos (lim t l u)
  by_cases eq : i = j
  · rwa [eq]
  · exact (none ⟨i,j,eq,e,k⟩).elim

end DecisiveProbes
end

#print axioms DecisiveProbes.necessary
#print axioms DecisiveProbes.one_landmark
#print axioms DecisiveProbes.need_two
