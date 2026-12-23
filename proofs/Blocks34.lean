import Prior34

namespace Blocks34
set_option autoImplicit false
open Classical
noncomputable section
variable {I J : Type} (p n : J → I)
def take (x y : J → ℝ) (A : I → Prop) (j : J) :=
  if y j < x j then (if A (p j) then y j else x j)
  else (if A (n j) then y j else x j)
def ordered (x y : J → ℝ) (a b : I) (j : J) :=
  if y j < x j then (if p j = a ∧ n j = b then y j else x j)
  else (if n j = a ∧ p j = b then y j else x j)

variable (T : (J → ℝ) → Prop)
def Corners := ∀ x y, T x → T y → ∀ A, T (take p n x y A)

theorem isolate (cl : Corners p n T)
    (x y : J → ℝ) (hx : T x) (hy : T y) (a b : I) :
    T (ordered p n x y a b) := by
  let q := take p n x y (fun i => i = a)
  have eq : ordered p n x y a b = take p n q x (fun i => i ≠ b) := by
    funext j
    rcases lt_trichotomy (y j) (x j) with t|t|t
    · by_cases u : p j = a <;> by_cases v : n j = b <;>
        simp [ordered,q,take,t,not_lt.mpr t.le,u,v]
    · simp [ordered,q,take,t]
    · by_cases u : n j = a <;> by_cases v : p j = b <;>
        simp [ordered,q,take,t,not_lt.mpr t.le,u,v]
  rw [eq]
  exact cl _ _ (cl x y hx hy _) hx _

theorem swap_block (cl : Corners p n T)
    (x y : J → ℝ) (hx : T x) (hy : T y) (a b : I) :
    T (fun j => if (p j = a ∧ n j = b) ∨ (n j = a ∧ p j = b)
       then y j else x j) := by
  have h0 := isolate p n T cl x y hx hy a b
  have h1 := isolate p n T cl _ y h0 hy b a
  convert h1 using 1
  funext j
  rcases lt_trichotomy (y j) (x j) with t|t|t
  · by_cases u : p j = a ∧ n j = b
    · simp [ordered,t,u]
    · simp [ordered,t,u, and_comm]
  · simp [ordered,t]
  · by_cases u : n j = a ∧ p j = b
    · simp [ordered,not_lt.mpr t.le,u]
    · simp [ordered,not_lt.mpr t.le,u,and_comm]
end
end Blocks34
#print axioms Blocks34.isolate
#print axioms Blocks34.swap_block
