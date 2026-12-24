import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

namespace Cover40
set_option autoImplicit false
variable {Q R X : Type}

inductive Tree (Q R : Type) where
  | answer (bad : Bool)
  | ask (a : Q) (k : R → Tree Q R)
def run (r : Q → R) : Tree Q R → List Q × Bool
  | .answer b => ([], b)
  | .ask a k => let z := run r (k (r a)); (a :: z.1, z.2)

theorem replay (r s : Q → R) (t : Tree Q R)
    (agree : ∀ a ∈ (run r t).1, r a = s a) : run r t = run s t := by
  induction t with
  | answer _ => rfl
  | ask a k ih =>
    have p := agree a (by simp [run])
    have g := ih (r a) (fun b hb => agree b (by simp [run,hb]))
    simp only [run, ← p, g]

/-- Any protected peak must be hit along ONE fixed good history. -/
theorem forced (g : Q → R) (hit : X → Q → Prop) (bad : X → Q → R)
    (t : Tree Q R) (safe : (run g t).2 = false)
    (reject : ∀ p, (run (bad p) t).2 = true)
    (miss : ∀ p a, ¬hit p a → g a = bad p a) :
    ∀ p, ∃ a ∈ (run g t).1, hit p a := by
  classical
  intro p
  by_contra h
  have e := replay g (bad p) t (fun a ha => miss p a (fun b => h ⟨a,ha,b⟩))
  rw [e, reject p] at safe
  contradiction

/-- beta is a shared drift. Only local noise is allowed to vary across addresses. -/
def noise (lo hi beta eps loss : ℝ) : ℝ :=
  min eps (lo + beta + eps - (max (lo + 2*beta) (hi - loss) - beta))

theorem noiseValid (lo hi beta eps loss : ℝ) (he : 0 ≤ eps) :
    -eps ≤ max (-eps) (noise lo hi beta eps loss) ∧
    max (-eps) (noise lo hi beta eps loss) ≤ eps := by
  exact ⟨le_max_left _ _,max_le (by linarith) (min_le_left _ _)⟩

theorem hidden (lo hi beta eps loss : ℝ) (f : ℝ → ℝ) (mono : Monotone f) (he : 0 ≤ eps)
    (h : ¬f (lo+beta+eps) < f (hi-loss-beta-eps)) :
    f (lo+beta+eps) = f (max (lo+2*beta) (hi-loss) - beta +
      max (-eps) (noise lo hi beta eps loss)) := by
  let v := max (lo+2*beta) (hi-loss)
  have hp : lo + 2*beta ≤ v := le_max_left _ _
  have hu : lo+beta+eps-(v-beta) ≤ eps := by linarith
  change f _ = f (v-beta + max (-eps) (min eps (lo+beta+eps-(v-beta))))
  rw [min_eq_right hu]
  by_cases small : -eps ≤ lo+beta+eps-(v-beta)
  · rw [max_eq_right small]
    congr 1
    linarith
  · rw [max_eq_left (le_of_not_ge small)]
    apply le_antisymm (mono (by linarith))
    by_cases top : hi-loss ≤ lo+2*beta
    · have hv : v = lo + 2*beta := max_eq_left top
      apply mono
      linarith
    · have hv : v = hi-loss := max_eq_right (le_of_not_ge top)
      rw [hv, ← sub_eq_add_neg]
      exact not_lt.mp h

theorem detected (lo hi beta eps loss actual drift err : ℝ)
    (f : ℝ → ℝ) (mono : Monotone f)
    (d : hi-loss ≤ actual) (c : -beta ≤ drift) (e : -eps ≤ err)
    (cut : f (lo+beta+eps) < f (hi-loss-beta-eps)) :
    f (lo+beta+eps) < f (actual+drift+err) :=
  lt_of_lt_of_le cut (mono (by linarith))

theorem pricePath (lo hi beta : ℝ) (eps : Q → ℝ) (loss : X → Q → ℝ)
    (f : Q → ℝ → ℝ) (mono : ∀ a, Monotone (f a))
    (t : Tree Q ℝ)
    (good : (run (fun a => f a (lo+beta+eps a)) t).2 = false)
    (reject : ∀ p, ∀ e : Q → ℝ, (∀ a, -eps a ≤ e a ∧ e a ≤ eps a) →
      (run (fun a => f a (max (lo+2*beta) (hi-loss p a) - beta + e a)) t).2 = true)
    (he : ∀ a, 0 ≤ eps a) :
    ∀ p, ∃ a ∈ (run (fun a => f a (lo+beta+eps a)) t).1,
      f a (lo+beta+eps a) < f a (hi-loss p a-beta-eps a) := by
  let e (p : X) (a : Q) := max (-eps a) (noise lo hi beta (eps a) (loss p a))
  apply forced _ _ (fun p a => f a (max (lo+2*beta) (hi-loss p a) - beta + e p a)) t good
  · exact fun p => reject p (e p) (fun a => noiseValid _ _ _ _ _ (he a))
  · exact fun p a h => hidden _ _ _ _ _ _ (mono a) (he a) h

theorem strictCut (tau gamma eps bias loss : ℝ) :
    tau - gamma + bias + eps < tau + gamma - loss - bias - eps ↔
    loss < 2*(gamma - (bias + eps)) := by
  constructor <;> intro h <;> linarith

/-- Interpretation of the same transcript under two different output contracts. -/
def promised (t g x : ℝ) : Prop := x ≤ t-g ∨ t+g ≤ x
def legal (t g x : ℝ) (a : Option Bool) : Prop :=
  match a with
  | some false => x ≤ t
  | some true => t < x
  | none => t-g < x ∧ x < t+g

theorem contractGap (t g lo actual alt : ℝ) (gpos : 0 < g)
    (large : t+g ≤ actual) (small : alt ≤ t)
    (lower : t-g ≤ lo) :
    (∀ x : ℝ, lo < x → promised t g x → t < x) ∧
    ¬ ∃ a, legal t g actual a ∧ legal t g alt a := by
  constructor
  · intro x hx hg
    rcases hg with h|h <;> linarith
  · rintro ⟨a, ha, hb⟩
    cases a with
    | none =>
      exact not_lt.mpr large ha.2
    | some b =>
      cases b with
      | false =>
        change actual ≤ t at ha
        linarith
      | true => exact not_lt.mpr small hb

/-- For the fixed I list one full-U alternative can defeat all mixed
    prefixes below six payload bits. The shorter I alternative handles pure H. -/
theorem cheaper (h k : ℕ) (bound : h + 3*k < 6) :
    (k = 0 ∧ 7+h ≤ 12) ∨ (0 < k ∧ 7+h ≤ 9) := by
  omega
end Cover40
#print axioms Cover40.replay
#print axioms Cover40.forced
#print axioms Cover40.noiseValid
#print axioms Cover40.hidden
#print axioms Cover40.detected
#print axioms Cover40.pricePath
#print axioms Cover40.strictCut
#print axioms Cover40.contractGap
#print axioms Cover40.cheaper
