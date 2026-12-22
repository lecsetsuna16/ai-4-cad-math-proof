import Decision15
/-! A common observable transcript for adaptive tests, and a lower
certificate for two budgets of open-interval tests. No discretization
of the space of possible probe positions is assumed here. -/
set_option autoImplicit false
noncomputable section
namespace Budget15

variable {A : Type}

inductive Tree (A : Type) where
  | leaf (v : Bool)
  | ask (a : A) (next : ℝ → Tree A)

def possible (f η : A → ℝ) (b : Bool) : Tree A → Prop
  | .leaf v => v = b
  | .ask a k => ∃ y, |y - f a| ≤ η a ∧ possible f η b (k y)

def path (o : A → ℝ) : Tree A → List A
  | .leaf _ => []
  | .ask a k => a :: path o (k (o a))

def answer (o : A → ℝ) : Tree A → Bool
  | .leaf b => b
  | .ask a k => answer o (k (o a))

theorem replay (f η o : A → ℝ) (p : Tree A)
    (ok : ∀ a ∈ path o p, |o a - f a| ≤ η a) :
    possible f η (answer o p) p := by
  induction p with
  | leaf b => exact rfl
  | ask a k ih =>
    rw [path] at ok
    exact ⟨o a,ok a (by simp),ih (o a) (fun i h => ok i (by simp [h]))⟩

/-- The same path on the passing object must eliminate every complete
alternative. The allowable action set may be infinite. -/
theorem necessary (f g η : A → ℝ) (p : Tree A)
    (nn : ∀ a, 0 ≤ η a) (smaller : ∀ a, g a ≤ f a)
    (good : ∀ b, possible f η b p → b = true)
    (bad : ∀ b, possible g η b p → b = false) :
    ∃ a ∈ path (fun i => f i - η i) p, 2 * η a < f a - g a := by
  let o := fun i => f i - η i
  have yes := good _ (replay f η o p (by
    intro a _
    dsimp [o];rw [abs_le];constructor <;> linarith [nn a]))
  by_contra! h
  have no := bad _ (replay g η o p (by
    intro a ha
    dsimp [o];rw [abs_le];constructor <;> linarith [smaller a,h a ha]))
  rw [yes] at no
  contradiction

structure Window where
  d : Bool
  l : ℝ
  r : ℝ

def covers (xs : List Window) (p q : ℝ) :=
  ∀ x, p ≤ x → x ≤ q → ∃ a ∈ xs, a.l < x ∧ x < a.r

def count (c : Bool) (xs : List Window) := (xs.filter (·.d == c)).length

/-- If a point is hit, peeling off a covering test moves the required
left endpoint to its *open* right endpoint. -/
theorem peel {xs : List Window} {p q : ℝ} (cov : covers xs p q)
    {ys zs : List Window} {a : Window} (e : xs = ys ++ a :: zs)
    (hit : a.l < p ∧ p < a.r) :
    covers (ys ++ zs) a.r q ∧
    count true xs = count true (ys ++ zs) + (if a.d then 1 else 0) ∧
    count false xs = count false (ys ++ zs) + (if a.d then 0 else 1) := by
  constructor
  · intro x hx hq
    obtain ⟨w, hw, h⟩ := cov x (hit.2.le.trans hx) hq
    rw [e,List.mem_append,List.mem_cons] at hw
    refine ⟨w,List.mem_append.mpr ?_,h⟩
    rcases hw with h'|h'|h'
    · exact Or.inl h'
    · subst w; linarith [h.2]
    · exact Or.inr h'
  · rw [e]
    cases hd : a.d <;> simp [count,List.filter_append,hd] <;> omega

/-- A supersolution U of the continuous frontier recurrence rules out
even arbitrary real query choices. A strict gap at the right is required.
The recurrence can also be checked on just the rectangle of a budget. -/
theorem frontier (L H : ℝ) (U : ℕ → ℕ → ℝ) (D R : ℕ) (Allowed : Window → Prop)
    (start : L ≤ U 0 0)
    (step : ∀ (i j : ℕ) (a : Window), Allowed a → i+(if a.d then 1 else 0) ≤ D →
       j+(if a.d then 0 else 1) ≤ R →
       U i j ≤ H → a.l < U i j → a.r ≤ U (i+(if a.d then 1 else 0)) (j+(if a.d then 0 else 1)))
    (stop : ∀ i ≤ D, ∀ j ≤ R, U i j ≤ H)
    (xs : List Window) (adm : ∀ w ∈ xs, Allowed w) (d : count true xs ≤ D) (r : count false xs ≤ R) :
    ¬ covers xs L H := by
  intro cov
  suffices aux : ∀ n, ∀ (ys : List Window), ys.length ≤ n → (∀ w ∈ ys, Allowed w) →
      ∀ (i j : ℕ), i + count true ys ≤ D → j + count false ys ≤ R →
        covers ys (U i j) H → False by
    exact aux xs.length xs le_rfl adm 0 0 (by omega) (by omega)
      (fun x h => cov x (start.trans h))
  intro n
  induction n with
  | zero =>
    intro ys len allowed i j hi hj c
    obtain ⟨a,ha,_⟩ := c _ le_rfl (stop i (by omega) j (by omega))
    simp [List.eq_nil_of_length_eq_zero (by omega : ys.length = 0)] at ha
  | succ n ih =>
    intro ys len allowed i j hi hj c
    have endp := stop i (by omega) j (by omega)
    obtain ⟨a,ha,hit⟩ := c _ le_rfl endp
    obtain ⟨l,r,e⟩ := List.append_of_mem ha
    obtain ⟨new,hd,hr⟩ := peel c e hit
    have bound := step i j a (allowed a ha) (by omega) (by omega) endp hit.1
    have short : (l ++ r).length ≤ n := by
      rw [e] at len
      simp only [List.length_append,List.length_cons] at len ⊢
      omega
    have rest : ∀ w ∈ l ++ r, Allowed w := by
      intro w hw
      apply allowed
      simp only [e,List.mem_append,List.mem_cons] at hw ⊢
      tauto
    exact ih _ short rest (i+(if a.d then 1 else 0)) (j+(if a.d then 0 else 1))
      (by omega) (by omega) (fun x h => new x (bound.trans h))

end Budget15
end

#print axioms Budget15.replay
#print axioms Budget15.necessary
#print axioms Budget15.peel
#print axioms Budget15.frontier
