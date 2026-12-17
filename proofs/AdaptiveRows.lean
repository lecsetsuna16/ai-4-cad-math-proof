import GraphProbe
import Mathlib.Data.Fin.SuccPred
/-! A rank obstruction on a common adaptive transcript. An action may
return a whole function. The link from a row kernel to a constant
transcript and the task separation are the geometric hypotheses. -/
set_option autoImplicit false
set_option maxHeartbeats 850000
noncomputable section
open Finset
open scoped Classical
namespace AdaptiveRows
abbrev Vec (n : ℕ) := Fin n → ℝ
def linear {n : ℕ} (f : Vec n → ℝ) : Prop :=
  ∀ (x y : Vec n) (t : ℝ), f (fun j => x j+t*y j) = f x + t*f y

theorem zero {n : ℕ} (f : Vec n → ℝ) (h : linear f) : f 0 = 0 := by
  have u := h 0 0 1
  simp at u
  change f 0 = f 0 + f 0 at u
  linarith

theorem kernel {m n : ℕ} (small : m < n) (A : Fin m → Vec n → ℝ)
    (lin : ∀ i, linear (A i)) :
    ∃ x : Vec n, x ≠ 0 ∧ ∀ i, A i x = 0 := by
  induction m generalizing n with
  | zero =>
    refine ⟨fun _ => 1,?_,fun i => Fin.elim0 i⟩
    intro h
    have k := congrFun h ⟨0,small⟩
    simp at k
  | succ m ih =>
    cases n with
    | zero => omega
    | succ n =>
      let e : Vec (n+1) := Fin.cons 1 (0 : Vec n)
      let pad (x : Vec n) : Vec (n+1) := Fin.cons 0 x
      have nz : e ≠ 0 := by
        intro h
        have k := congrFun h 0
        simp [e] at k
      by_cases free : ∀ i, A i e = 0
      · exact ⟨e,nz,free⟩
      obtain ⟨i,hi⟩ := not_forall.mp free
      let lift (x : Vec n) : Vec (n+1) :=
        fun j => pad x j + (-(A i (pad x))/A i e)*e j
      have clear (x : Vec n) : A i (lift x) = 0 := by
        dsimp [lift]
        rw [lin i,div_mul_cancel₀ _ hi]
        ring
      have keep (x : Vec n) (j : Fin n) : lift x j.succ = x j := by simp [lift,pad,e]
      let B (k : Fin m) (x : Vec n) := A (i.succAbove k) (lift x)
      have linB : ∀ k, linear (B k) := by
        intro k x y t
        have a : pad (fun j => x j + t*y j) = fun j => pad x j+t*pad y j := by
          funext j
          cases j using Fin.cases <;> simp [pad]
        have b : lift (fun j => x j + t*y j) = fun j => lift x j+t*lift y j := by
          funext j
          unfold lift
          rw [a,lin i]
          ring
        unfold B
        rw [b,lin (i.succAbove k)]
      obtain ⟨x,hx,k⟩ := ih (Nat.lt_of_succ_lt_succ small) B linB
      refine ⟨lift x,?_,?_⟩
      · intro h
        exact hx (funext fun j => (keep x j).symm.trans (congrFun h j.succ))
      · intro j
        by_cases h : j = i
        · rw [h];exact clear _
        obtain ⟨v,rfl⟩ := Fin.exists_succAbove_eq h
        exact k v

def boundary {n : ℕ} (a : ℝ) (x : Vec n) : Prop :=
  (∀ j, |x j| ≤ a) ∧ ∃ j, |x j| = a

theorem scale {m n : ℕ} (small : m < n) (A : Fin m → Vec n → ℝ)
    (lin : ∀ i, linear (A i)) {a : ℝ} (pos : 0 < a) :
    ∃ x : Vec n, boundary a x ∧ ∀ i, A i x = 0 := by
  obtain ⟨v,ne,ok⟩ := kernel small A lin
  have np : 0 < n := by omega
  obtain ⟨j,_,mx⟩ := exists_max_image univ (fun i => |v i|) ⟨⟨0,np⟩,mem_univ _⟩
  have hp : 0 < |v j| := by
    by_contra! l
    apply ne
    funext i
    exact abs_nonpos_iff.mp ((mx i (mem_univ _)).trans l)
  let t := a / |v j|
  have tp : 0 < t := div_pos pos hp
  have key : t*|v j| = a := div_mul_cancel₀ _ hp.ne'
  refine ⟨fun i => t*v i,⟨?_,j,?_⟩,?_⟩
  · intro i
    rw [abs_mul,abs_of_pos tp]
    exact (mul_le_mul_of_nonneg_left (mx i (mem_univ _)) tp.le).trans key.le
  · rw [abs_mul,abs_of_pos tp,key]
  · intro i
    have c := lin i 0 v t
    simpa [zero _ (lin i),ok i] using c

/-- The next action sees all earlier replies. The same constant
transcript may force a bad pair even for sequential policies. -/
theorem adaptive {I J Q : Type} {m n k : ℕ} {a eps eta d : ℝ}
    (small : k < n) (pos : 0 < a)
    (A : (Fin m → I) → Fin k → Vec n → ℝ) (lin : ∀ s i, linear (A s i))
    (read : Vec n → I → J → ℝ) (goal : Vec n → Q → ℝ)
    (quiet : ∀ s x, boundary a x → (∀ i, A s i x = 0) →
       ∀ i j, |read x (s i) j-d| ≤ eta)
    (far : ∀ x : Vec n, boundary a x → ∃ q, 2*eps < |goal x q-goal (-x) q|)
    (act : (i : Fin m) → (Fin i.val → J → ℝ) → I)
    (decode : (Fin m → J → ℝ) → Q → ℝ) :
    ¬ (∀ (x : Vec n) (y : Fin m → J → ℝ), boundary a x →
        (∀ (i : Fin m) j, |read x (act i (fun k => y ⟨k.val,lt_trans k.isLt i.isLt⟩)) j-y i j| ≤ eta) →
        ∀ q, |decode y q-goal x q| ≤ eps) := by
  intro safe
  let y : Fin m → J → ℝ := fun _ _ => d
  let s : Fin m → I := fun i => act i (fun _ _ => d)
  obtain ⟨x,hx,kx⟩ := scale small (A s) (lin s) pos
  have hy : boundary a (-x) := by simpa [boundary] using hx
  have ky (i : Fin k) : A s i (-x) = 0 := by
    have v := lin s i 0 x (-1)
    simpa [zero _ (lin s i),kx i] using v
  obtain ⟨q,t⟩ := far x hx
  have f := abs_le.mp (safe x y hx (quiet s x hx kx) q)
  have b := abs_le.mp (safe (-x) y hy (quiet s (-x) hy ky) q)
  exact (not_le_of_gt t) (abs_le.mpr ⟨by linarith,by linarith⟩)

end AdaptiveRows
end

#print axioms AdaptiveRows.zero
#print axioms AdaptiveRows.kernel
#print axioms AdaptiveRows.scale
#print axioms AdaptiveRows.adaptive
