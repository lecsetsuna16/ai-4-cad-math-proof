import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Glued30
set_option autoImplicit false

variable {X Y I Q : Type}

def fits (P : X → Prop) (ok : X → I → Prop) : Prop :=
  ∃ x, P x ∧ ∀ i, ok x i

-- A single global source image works for all faces at the same time.
theorem carry (P : X → Prop) (T : Y → Prop) (a : X → I → Prop) (b : Y → I → Prop)
    (lift : ∀ x, P x → ∃ y, T y ∧ ∀ i, a x i → b y i) :
    fits P a → fits T b := by
  rintro ⟨x,h,s⟩
  obtain ⟨y,m,k⟩ := lift x h
  exact ⟨y,m,fun i => k i (s i)⟩

-- At a peak the passing set is contained in the passing set of every local point.
-- This is a statement about deterministic rejection evidence, not physical reads.
def rejects (P : X → Prop) (a : X → Q → Prop) (S : Q → Prop) : Prop :=
  ¬ ∃ x, P x ∧ ∀ q, S q → a x q

theorem compress_sites (P : X → Prop) (ok : X → Q → Prop)
    (region : Q → I) (peak : I → Q)
    (dom : ∀ x q, P x → ok x (peak (region q)) → ok x q)
    (S : Q → Prop) (bad : rejects P ok S) :
    rejects P ok (fun p => ∃ q, S q ∧ p = peak (region q)) := by
  rintro ⟨x,h,s⟩
  exact bad ⟨x,h,fun q m => dom x q h (s _ ⟨q,m,rfl⟩)⟩

-- Exact iff for any subset of regions, with closed acceptance at equality.
theorem threshold_test (P : X → Prop) (ok : X → Q → Prop)
    (weight : X → I → ℝ) (cap : I → ℝ) (peak : I → Q)
    (iff0 : ∀ x i, P x → (ok x (peak i) ↔ weight x i ≤ cap i))
    (S : I → Prop) :
    rejects P ok (fun q => ∃ i, S i ∧ q = peak i) ↔
      ¬ ∃ x, P x ∧ ∀ i, S i → weight x i ≤ cap i := by
  constructor
  · rintro h ⟨x,p,f⟩
    apply h
    refine ⟨x,p,?_⟩
    rintro q ⟨i,si,rfl⟩
    exact (iff0 x i p).mpr (f i si)
  · rintro h ⟨x,p,f⟩
    exact h ⟨x,p,fun i si => (iff0 x i p).mp (f _ ⟨i,si,rfl⟩)⟩

theorem positive_weight {w q : ℝ} (lo : 4/5 ≤ w) (a : 0 ≤ q) (b : q ≤ 1/4) :
    19/20 ≤ 1+(w-1)*q := by
  linarith [mul_nonneg (sub_nonneg.mpr lo) a]

theorem clear_cut {w K q t : ℝ} (hp : 0 < 1+(w-1)*q) :
    K*w*q/(1+(w-1)*q) ≤ t ↔ w*((K-t)*q) ≤ t*(1-q) := by
  rw [div_le_iff₀ hp]
  constructor <;> intro h <;> linarith

theorem monotone_bump {w K p q : ℝ} (wpos : 0 < w) (kpos : 0 < K)
    (dp : 0 < 1+(w-1)*p) (dq : 0 < 1+(w-1)*q) (h : p ≤ q) :
    K*w*p/(1+(w-1)*p) ≤ K*w*q/(1+(w-1)*q) := by
  rw [div_le_div_iff₀ dp dq]
  linarith [mul_le_mul_of_nonneg_left h (mul_pos kpos wpos).le]

theorem joint_bad {a b x y s : ℝ} (coupled : x+y = s) (gap : a+b < s) :
    ¬ (x ≤ a ∧ y ≤ b) := by
  rintro ⟨h,k⟩
  linarith

-- Shifted disk peak: for |a|<1/8, b² >= (1/8-a)(3/8+a).
theorem disk_center (a b : ℝ) :
    (1/2-(a^2+b^2))^2-(1/4-a^2-b^2+4*a^2*b^2) = (a^2-b^2)^2 := by ring

theorem disk_shift (a b : ℝ) :
    15/64-(1/4-a^2-b^2+4*a^2*b^2) =
      (1-4*a^2)*(b^2-(1/8-a)*(3/8+a)) +
      (1/8-a)*(1/4-4*a^2*(3/8+a)) := by ring

-- Finite adaptive traces. Each actual cut stable to the right gives a simultaneous
-- right neighborhood. No uniform bound over the whole countable menu is assumed.
theorem prefix_right (obs : ℝ → Q → Y) (t : ℝ)
    (stable : ∀ q, ∃ r, t < r ∧ ∀ x, t < x → x < r → obs x q = obs t q) :
    ∀ trace : List Q, ∃ r, t < r ∧ ∀ x, t < x → x < r →
      ∀ q ∈ trace, obs x q = obs t q := by
  intro trace
  induction trace with
  | nil =>
    refine ⟨t+1, by linarith, ?_⟩
    intro x _ _ q h
    simp at h
  | cons q qs ih =>
    obtain ⟨a,ha,sa⟩ := stable q
    obtain ⟨b,hb,sb⟩ := ih
    refine ⟨min a b, lt_min ha hb, ?_⟩
    intro x hx hr p hp
    rcases List.mem_cons.mp hp with e|e
    · rw [e]
      exact sa x hx (lt_of_lt_of_le hr (min_le_left _ _))
    · exact sb x hx (lt_of_lt_of_le hr (min_le_right _ _)) p e

#print axioms Glued30.carry
#print axioms Glued30.compress_sites
#print axioms Glued30.threshold_test
#print axioms Glued30.positive_weight
#print axioms Glued30.clear_cut
#print axioms Glued30.monotone_bump
#print axioms Glued30.joint_bad
#print axioms Glued30.disk_center
#print axioms Glued30.disk_shift
#print axioms Glued30.prefix_right
end Glued30
