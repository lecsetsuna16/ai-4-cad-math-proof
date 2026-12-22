import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith

/-! Disjoint sets of useful actions on one feasible transcript.
The geometric bounds and realizability of designs are hypotheses. -/
namespace Pack18
set_option autoImplicit false
noncomputable section
variable {A : Type}

inductive Policy (A : Type) where
  | stop (answer : Bool)
  | read (a : A) (k : ℝ → Policy A)

def walk (o : A → ℝ) : Policy A → List A
 | .stop _ => []
 | .read a k => a :: walk o (k (o a))

def result (o : A → ℝ) : Policy A → Bool
 | .stop b => b
 | .read a k => result o (k (o a))

def possible (f e : A → ℝ) (b : Bool) : Policy A → Prop
 | .stop v => v = b
 | .read a k => ∃ y, |y-f a| ≤ e a ∧ possible f e b (k y)

theorem replay (o f e : A → ℝ) (p : Policy A)
    (ok : ∀ a ∈ walk o p, |o a-f a| ≤ e a) :
    possible f e (result o p) p := by
  induction p with
  | stop => exact rfl
  | read a k ih =>
    rw [walk] at ok
    exact ⟨o a,ok a (by simp),ih (o a) (fun v h => ok v (by simp [h]))⟩

theorem forced (o f e : A → ℝ) (p : Policy A)
    (yes : result o p = true)
    (bad : ∀ b, possible f e b p → b = false) :
    ∃ a ∈ walk o p, e a < |o a-f a| := by
  by_contra! h
  have no := bad _ (replay o f e p h)
  rw [yes] at no
  contradiction

def price (c : A → ℕ) (xs : List A) := (xs.map c).sum

theorem one (c : A → ℕ) {xs : List A} {a : A} (ha : a ∈ xs) :
    c a ≤ price c xs := by
  obtain ⟨l,r,e⟩ := List.append_of_mem ha
  rw [e];simp [price];omega

theorem two (c : A → ℕ) {xs : List A} {a b : A} (ha : a ∈ xs)
    (hb : b ∈ xs) (ne : a ≠ b) :
    c a + c b ≤ price c xs := by
  obtain ⟨l,r,e⟩ := List.append_of_mem ha
  rw [e,List.mem_append,List.mem_cons] at hb
  have r' : b ∈ l ++ r := by
    rw [List.mem_append]
    rcases hb with x|x|x
    · exact Or.inl x
    · exact False.elim (ne x.symm)
    · exact Or.inr x
  have t := one c r'
  rw [e]
  simp [price] at t ⊢
  omega

theorem disjoint (p : Policy A) (o f g h e : A → ℝ) (c : A → ℕ)
    (ok : ∀ a, |o a-f a| ≤ e a)
    (yes : ∀ b, possible f e b p → b = true)
    (badG : ∀ b, possible g e b p → b = false)
    (badH : ∀ b, possible h e b p → b = false)
    (costG : ∀ a, e a < |o a-g a| → 2 ≤ c a)
    (costH : ∀ a, e a < |o a-h a| → 2 ≤ c a)
    (sep : ∀ a, e a < |o a-g a| → |o a-h a| ≤ e a) :
    4 ≤ price c (walk o p) := by
  have y := yes _ (replay o f e p (fun a _ => ok a))
  obtain ⟨a,ha,ga⟩ := forced o g e p y badG
  obtain ⟨b,hb,hb'⟩ := forced o h e p y badH
  have ne : a ≠ b := by
    intro t;subst b;exact (not_lt_of_ge (sep a ga)) hb'
  exact le_trans (Nat.add_le_add (costG a ga) (costH b hb')) (two c ha hb ne)

theorem center {a b e : ℝ} (bound : |a-b| ≤ 2*e) :
    |(a+b)/2-a| ≤ e ∧ |(a+b)/2-b| ≤ e := by
  rw [abs_le] at bound
  rw [abs_le,abs_le]
  exact ⟨⟨by linarith,by linarith⟩,by linarith,by linarith⟩

theorem upper_reply {a b e : ℝ} (oneSide : a ≤ b) (bound : b-a ≤ 2*e) :
    |a+e-b| ≤ e := by rw [abs_le];constructor <;> linarith

end
end Pack18

#print axioms Pack18.replay
#print axioms Pack18.forced
#print axioms Pack18.one
#print axioms Pack18.two
#print axioms Pack18.disjoint
#print axioms Pack18.center
#print axioms Pack18.upper_reply
