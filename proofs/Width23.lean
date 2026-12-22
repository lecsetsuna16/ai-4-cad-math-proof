import Mathlib.LinearAlgebra.Pi
import Mathlib.Data.Finset.Max
import Mathlib.Tactic.Abel
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/- No CAD or quantizer axioms. The real input to the path theorem is a
linear operator on the accepting path and the certified cube premise. -/
namespace Width23
set_option autoImplicit false
open Finset
noncomputable section

def Rim {r : ℕ} (x : Fin r → ℝ) : Prop :=
  (∀ j, |x j| ≤ 1) ∧ ∃ i, |x i| = 1

-- Elementary elimination with one pivot, avoiding a choice of CAD basis.
private theorem fewer {r n : ℕ} (h : n < r)
    (A : (Fin r → ℝ) →ₗ[ℝ] (Fin n → ℝ)) : ∃ x, A x = 0 ∧ x ≠ 0 := by
  induction n generalizing r with
  | zero =>
    rcases r with _|r
    · omega
    refine ⟨fun _ => 1, funext (fun i => Fin.elim0 i), fun he => ?_⟩
    exact one_ne_zero (congrFun he 0)
  | succ n ih =>
    rcases r with _|r
    · omega
    let e : Fin (r+1) → ℝ := Fin.cons 1 (fun _ => 0)
    by_cases h0 : A e = 0
    · exact ⟨e,h0,fun he => one_ne_zero (show (1:ℝ) = 0 from congrFun he 0)⟩
    have ne : ∃ i, A e i ≠ 0 := by
      by_contra! hn
      exact h0 (funext hn)
    obtain ⟨i,hi⟩ := ne
    let J : (Fin r → ℝ) →ₗ[ℝ] (Fin (r+1) → ℝ) := {
      toFun := fun x => Fin.cons 0 x
      map_add' := by intros; ext j; cases j using Fin.cases <;> simp
      map_smul' := by intros; ext j; cases j using Fin.cases <;> simp }
    let P : (Fin r → ℝ) →ₗ[ℝ] (Fin (r+1) → ℝ) := {
      toFun := fun x => J x - (A (J x) i / A e i) • e
      map_add' := by intro x y; simp only [map_add,Pi.add_apply,add_div,add_smul]; abel
      map_smul' := by intro c x; simp [mul_div_assoc, smul_sub, smul_smul] }
    let σ := Equiv.swap i 0
    let drop : (Fin (n+1) → ℝ) →ₗ[ℝ] (Fin n → ℝ) := {
      toFun := fun x j => x (σ j.succ)
      map_add' := by intros; rfl
      map_smul' := by intros; rfl }
    obtain ⟨x,hx,hn⟩ := ih (show n < r by omega) (drop.comp (A.comp P))
    refine ⟨P x, ?_, fun bad => hn (funext fun j => ?_)⟩
    · ext j
      obtain ⟨k,rfl⟩ := σ.surjective j
      cases k using Fin.cases with
      | zero => simp [σ,P,div_mul_cancel₀ _ hi, map_sub,map_smul]
      | succ k => exact congrFun hx k
    · have q := congrFun bad j.succ
      simpa [P,J,e] using q

theorem short_kernel {r n : ℕ} (h : n < r)
    (A : (Fin r → ℝ) →ₗ[ℝ] (Fin n → ℝ)) :
    ∃ y, Rim y ∧ A y = 0 := by
  obtain ⟨x,ha,hx⟩ := fewer h A
  have hn : ∃ j, x j ≠ 0 := by
    by_contra! he
    exact hx (funext he)
  obtain ⟨j,hj⟩ := hn
  obtain ⟨i,_,hi⟩ := Finset.exists_max_image univ (fun t => |x t|)
    ⟨j,mem_univ _⟩
  have hp : 0 < |x i| := lt_of_lt_of_le (abs_pos.mpr hj) (hi j (mem_univ _))
  refine ⟨|x i|⁻¹ • x, ⟨?_, i, ?_⟩, ?_⟩
  · intro k
    rw [Pi.smul_apply,smul_eq_mul,abs_mul,abs_inv,abs_abs]
    exact (inv_mul_le_iff₀ hp).mpr (by simpa using hi k (mem_univ k))
  · rw [Pi.smul_apply,smul_eq_mul,abs_mul,abs_inv,abs_abs,inv_mul_cancel₀ hp.ne']
  · rw [map_smul,ha,smul_zero]

theorem accepting_path {r n : ℕ} {X : Type}
    (A : (Fin r → ℝ) →ₗ[ℝ] (Fin n → ℝ))
    (source : (Fin r → ℝ) → X) (same : X → Prop) (bad : X → Prop)
    (replay : ∀ t, Rim t → A t = 0 → same (source t) ∧ same (source (-t)))
    (escape : ∀ t, Rim t → bad (source t) ∨ bad (source (-t)))
    (sound : ∀ z, same z → ¬ bad z) : r ≤ n := by
  by_contra! h
  obtain ⟨t,u,v⟩ := short_kernel h A
  obtain ⟨hp,hn⟩ := replay t u v
  rcases escape t u with b|b
  · exact sound _ hp b
  · exact sound _ hn b

theorem dominance {r : ℕ} (x a : Fin r → ℝ) (i : Fin r)
    (b : ∀ j, |x j| ≤ 1) (e : |x i| = 1) :
    |a i| - ∑ j ∈ univ.erase i, |a j| ≤ |∑ j, a j * x j| := by
  have bound : |∑ j ∈ univ.erase i, a j * x j| ≤ ∑ j ∈ univ.erase i, |a j| := by
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    apply Finset.sum_le_sum
    intro j _
    rw [abs_mul]
    simpa using mul_le_mul_of_nonneg_left (b j) (abs_nonneg (a j))
  have h := abs_sub (∑ j, a j * x j) (∑ j ∈ univ.erase i, a j * x j)
  have m : (∑ j, a j * x j) - (∑ j ∈ univ.erase i, a j * x j) = a i * x i := by
    exact sub_eq_of_eq_add (Finset.add_sum_erase _ _ (mem_univ i)).symm
  rw [m,abs_mul,e,mul_one] at h
  linarith

theorem sign_escape (y z rest h cap : ℝ) (hn : 0 ≤ h) (hz : h ≤ |z|)
    (over : cap < rest + y^2 + 2 * |y| * h + h^2) :
    cap < rest + (y + z)^2 ∨ cap < rest + (y - z)^2 := by
  have big : cap < rest + y^2 + 2 * |y*z| + z^2 := by
    rw [abs_mul]
    nlinarith [mul_le_mul_of_nonneg_left hz (abs_nonneg y),
      pow_le_pow_left₀ hn hz 2, sq_abs z]
  rcases le_total 0 (y*z) with u|u
  · rw [abs_of_nonneg u] at big
    left
    linarith
  · rw [abs_of_nonpos u] at big
    right
    linarith

-- The witness coordinates and the observed coordinates need not coincide.
theorem cube_path {r n : ℕ} {X : Type}
    (A : (Fin r → ℝ) →ₗ[ℝ] (Fin n → ℝ)) (R : Fin r → Fin r → ℝ)
    (y rest h : Fin r → ℝ) (cap : ℝ)
    (source : (Fin r → ℝ) → X) (same bad : X → Prop)
    (replay : ∀ t, Rim t → A t = 0 → same (source t) ∧ same (source (-t)))
    (diag : ∀ i, h i ≤ |R i i| - ∑ j ∈ univ.erase i, |R i j|)
    (pos : ∀ i, 0 ≤ h i)
    (over : ∀ i, cap < rest i + y i^2 + 2 * |y i| * h i + h i^2)
    (witness : ∀ x i, Rim x →
      cap < rest i + (y i + ∑ j, R i j * x j)^2 → bad (source x))
    (sound : ∀ z, same z → ¬ bad z) : r ≤ n := by
  refine accepting_path A source same bad replay ?_ sound
  intro x hx
  obtain ⟨i,e⟩ := hx.2
  have hz := (diag i).trans (dominance x (R i) i hx.1 e)
  rcases sign_escape _ _ _ _ _ (pos i) hz (over i) with a|a
  · exact Or.inl (witness x i hx a)
  · right
    apply witness (-x) i
    · exact ⟨fun j => by simpa using hx.1 j, i, by simpa using e⟩
    · simpa [Finset.sum_neg_distrib, sub_eq_add_neg] using a

theorem diameter_stop {x y t g d : ℝ} (safe : x ≤ t-g) (tooLarge : t+g ≤ y)
    (width : |x-y| ≤ d) (small : d < 2*g) : False := by
  linarith [(abs_le.mp width).1]

end
end Width23

#print axioms Width23.short_kernel
#print axioms Width23.accepting_path
#print axioms Width23.dominance
#print axioms Width23.sign_escape
#print axioms Width23.cube_path
#print axioms Width23.diameter_stop
