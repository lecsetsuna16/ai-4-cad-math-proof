import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

namespace Projection43
set_option autoImplicit false
variable {G B W I : Type}

def image (ok : G → Prop) (w : G → W) (s : W) := ∃ g, ok g ∧ w g = s
def paired (ok : G → Prop) (risk : B → Prop) (w : G → W) (v : B → W) :=
  ∃ g b, ok g ∧ risk b ∧ w g = v b

theorem sameWeight (ok : G → Prop) (risk : B → Prop) (w : G → W) (v : B → W) :
    paired ok risk w v ↔ ∃ s, image ok w s ∧ image risk v s := by
  constructor
  · rintro ⟨g,b,h,k,e⟩
    exact ⟨v b,⟨g,h,e⟩,⟨b,k,rfl⟩⟩
  · rintro ⟨_,⟨g,h,e⟩,⟨b,k,f⟩⟩
    exact ⟨g,b,h,k,e.trans f.symm⟩

/-- Equivalence against ALL future bad subsets is exactly weight-image equivalence
    when singleton challenges can be posed for each weight. -/
theorem universalReuse (ok small : G → Prop) (w : G → W) :
    (∀ R : W → Prop, paired ok R w id ↔ paired small R w id) ↔
    (∀ s, image ok w s ↔ image small w s) := by
  constructor
  · intro h s
    specialize h (fun t => t = s)
    constructor
    · rintro ⟨g,o,e⟩
      obtain ⟨p,b,k,l,f⟩ := h.mp ⟨g,s,o,rfl,e⟩
      exact ⟨p,k,Eq.trans f l⟩
    · rintro ⟨g,o,e⟩
      obtain ⟨p,b,k,l,f⟩ := h.mpr ⟨g,s,o,rfl,e⟩
      exact ⟨p,k,Eq.trans f l⟩
  · intro h R
    rw [sameWeight,sameWeight]
    exact exists_congr (fun s => and_congr (h s) Iff.rfl)

/-- Keep lower and upper obstructions, with the endpoints treated independently.
    The surviving good source need not be the one that passed the small test. -/
theorem endpoints (ok small : G → Prop) (w : G → ℝ) (l u : ℝ)
    (L U : Prop) (relax : ∀ g, ok g → small g)
    (lo : ∀ g, small g → l < w g ∨ (l = w g ∧ L))
    (hi : ∀ g, small g → w g < u ∨ (w g = u ∧ U))
    (inside : ∀ s, l < s → s < u → image ok w s)
    (left : L → image ok w l) (right : U → image ok w u) :
    ∀ s, image ok w s ↔ image small w s := by
  intro s
  constructor
  · rintro ⟨g,o,e⟩
    exact ⟨g,relax g o,e⟩
  · rintro ⟨g,a,rfl⟩
    rcases lo g a with h | ⟨h,k⟩
    · rcases hi g a with f | ⟨f,k⟩
      · exact inside (w g) h f
      · rw [f]
        exact right k
    · rw [← h]
      exact left k

/-- A disjoint-support deletion witness forces coverage of that support,
    even if a test may be placed anywhere. -/
theorem forcedSite (ok : G → Prop) (w : G → W) (test : I → G → Prop)
    (base : G → Prop) (used focus : I → Prop) (z : G)
    (prior : base z) (outside : ∀ i, ¬ focus i → test i z)
    (miss : ¬ image ok w (w z))
    (exactImage : ∀ s, image (fun g => base g ∧ ∀ i, used i → test i g) w s → image ok w s) :
    ∃ i, used i ∧ focus i := by
  classical
  by_contra h
  apply miss
  apply exactImage
  exact ⟨z,⟨prior,fun i t => outside i (fun k => h ⟨i,t,k⟩)⟩,rfl⟩

theorem gateMix (lo center t : ℝ) (a : 0 ≤ t) (b : t ≤ 1)
    (l : lo ≤ 0) (h : center ≤ 0) : (1-t)*lo+t*center ≤ 0 := by
  have k := mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr b) l
  exact add_nonpos k (mul_nonpos_of_nonneg_of_nonpos a h)

theorem strictDual (x y a b : ℝ) (u : x ≤ 0) (v : y < 0)
    (m : 0 ≤ a) (n : 0 < b) : a*x+b*y < 0 := by
  exact add_neg_of_nonpos_of_neg (mul_nonpos_of_nonneg_of_nonpos m u)
    (mul_neg_of_pos_of_neg n v)

theorem oneBit (w c : ℝ) (l : 1/2 ≤ w) (u : w < 3/4)
    (promise : (c-4 ≤ (1+3*w)/2) ∨ (3*(1+3*w)/2 ≤ c-4)) :
    (c < 6 ↔ c-4 ≤ (1+3*w)/2) ∧
    (6 ≤ c ↔ 3*(1+3*w)/2 ≤ c-4) := by
  rcases promise with q | q <;> constructor <;> constructor <;> intro h <;> linarith

theorem chainWeight (w y s : ℝ)
    (a : y ≤ w) (b : s ≤ y) (c : 9/16 ≤ s)
    (d : w ≤ y) (e : y ≤ s) (f : s ≤ 11/16) :
    w = y ∧ y = s ∧ 9/16 ≤ w ∧ w ≤ 11/16 ∧
    ¬(w < 17/32 ∨ 23/32 < w) := by
  refine ⟨le_antisymm d a,le_antisymm e b,by linarith,by linarith,?_⟩
  rintro (h | h) <;> linarith

/-- Strict rejection with no uniform slack in a half-open weight cell. -/
theorem openWeight (w D T : ℝ) (hw : w < 1)
    (defD : 2*D = 1+w) (paid : 2 ≤ T) : 5*D < 3*D+T := by
  linarith

/-- One global good and one global bad source defeat the branch picked by
    the strategy. The second batch may depend on the entire first reply. -/
theorem twoBatchObstruction {A C Y Z X : Type} (f : A → X → Y)
    (g : C → X → Z) (lab : X → Bool) (allowed : A → C → Prop)
    (hit : ∀ a, ∃ y, ∀ b, allowed a b →
      ∃ x t, f a x = y ∧ f a t = y ∧ g b x = g b t ∧ lab x ≠ lab t)
    (a : A) (pick : Y → C) (legal : ∀ y, allowed a (pick y))
    (answer : Y → Z → Bool)
    (correct : ∀ x, answer (f a x) (g (pick (f a x)) x) = lab x) : False := by
  obtain ⟨y,h⟩ := hit a
  obtain ⟨x,t,hx,ht,eq,opp⟩ := h (pick y) (legal y)
  have p := correct x
  have q := correct t
  rw [hx,eq] at p
  rw [ht] at q
  exact opp (p.symm.trans q)

def wins {S A : Type} (resolved : S → Prop) (step : S → A → S → Prop) : ℕ → S → Prop
  | 0, s => resolved s
  | n+1, s => resolved s ∨ ∃ a, ∀ t, step s a t → wins resolved step n t

/-- Adversarial graph. Each positive remaining budget has a response to every
    action. Reachable states must be unresolved, including when the policy stops early. -/
theorem dagLower {S A : Type} (resolved : S → Prop) (step : S → A → S → Prop)
    (trapped : ℕ → S → Prop)
    (ambiguous : ∀ n s, trapped n s → ¬ resolved s)
    (extend : ∀ n s, trapped (n+1) s → ∀ a, ∃ t, step s a t ∧ trapped n t)
    (n : ℕ) (s : S) (start : trapped n s) : ¬ wins resolved step n s := by
  induction n generalizing s with
  | zero => exact ambiguous 0 s start
  | succ n ih =>
    intro w
    rcases w with p | ⟨a,h⟩
    · exact ambiguous _ _ start p
    · obtain ⟨t,legal,bad⟩ := extend n s start a
      exact ih t bad (h t legal)

theorem vectorStep (m t a k : ℝ) (hp : 0 < a)
    (positive : 0 < m + k*t) :
    m*m + t*t < (m+a)*(m+a) + (t+k*a)*(t+k*a) := by
  have g := mul_pos hp positive
  have y := mul_self_nonneg a
  have z := mul_self_nonneg (k*a)
  linarith
end Projection43
#print axioms Projection43.sameWeight
#print axioms Projection43.universalReuse
#print axioms Projection43.endpoints
#print axioms Projection43.forcedSite
#print axioms Projection43.gateMix
#print axioms Projection43.strictDual
#print axioms Projection43.oneBit
#print axioms Projection43.chainWeight
#print axioms Projection43.openWeight
#print axioms Projection43.twoBatchObstruction
#print axioms Projection43.dagLower
#print axioms Projection43.vectorStep
