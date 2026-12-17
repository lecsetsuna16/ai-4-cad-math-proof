import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Data.Finset.Powerset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Fintype.Card
import Mathlib.Analysis.Convex.Hull
import Mathlib.Algebra.Module.Pi

/-!
# 第二轮：转换、模型不确定性与补测

Lean 4.24.0 / Mathlib v4.24.0. Lengths are in mm.
All states and all measurements in an error box are quantified over.
No probabilistic or linearity hypothesis. An experiment is a fixed batch.
-/
set_option autoImplicit false
noncomputable section
namespace Recovery

section Theory
variable {X Y B C I : Type*}

/-- The relation includes every possible observation, including adversarial noise. -/
def Achieves (obs : X → Y → Prop) (T : X → ℝ) (δ : ℝ) : Prop :=
  ∃ f : Y → ℝ, ∀ x y, obs x y → |f y - T x| ≤ δ

/-- Scalar recovery on arbitrary (possibly infinite) sets. No maximum is assumed. -/
theorem scalar_iff (obs : X → Y → Prop) (T : X → ℝ) (δ : ℝ) :
    Achieves obs T δ ↔
      ∀ x z y, obs x y → obs z y → |T x - T z| ≤ 2 * δ := by
  constructor
  · rintro ⟨f, hf⟩ x z y hx hz
    obtain ⟨a,b⟩ := abs_le.mp (hf x y hx)
    obtain ⟨c,d⟩ := abs_le.mp (hf z y hz)
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · intro h
    let L (y : Y) : Set ℝ := {a | ∃ x, obs x y ∧ a = T x - δ}
    refine ⟨fun y => sSup (L y), ?_⟩
    intro x y hx
    have lo : T x - δ ∈ L y := ⟨x, hx, rfl⟩
    have hi : ∀ a ∈ L y, a ≤ T x + δ := by
      rintro a ⟨z, hz, rfl⟩
      have bound := (abs_le.mp (h z x y hz hx)).2
      linarith
    have lower := le_csSup (show BddAbove (L y) from ⟨T x + δ, hi⟩) lo
    have upper := csSup_le (show (L y).Nonempty from ⟨_, lo⟩) hi
    exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- Identical conversion records may arise from previously equal or newly merged
source records. These two causes are disjoint. -/
theorem conversion_split (src : X → B) (convert : B → C) (T : X → ℝ)
    (δ : ℝ) (x z : X) :
    (convert (src x) = convert (src z) ∧ 2*δ < |T x - T z|) ↔
      (src x = src z ∧ 2*δ < |T x - T z|) ∨
      (src x ≠ src z ∧ convert (src x) = convert (src z) ∧ 2*δ < |T x - T z|) := by
  constructor
  · rintro ⟨he, hb⟩
    by_cases h : src x = src z
    · exact Or.inl ⟨h, hb⟩
    · exact Or.inr ⟨h, he, hb⟩
  · rintro (⟨he, hb⟩ | ⟨_, he, hb⟩)
    · exact ⟨congrArg convert he, hb⟩
    · exact ⟨he, hb⟩

/-- Extra measurements recomputed solely from the converted record cannot
distinguish an already merged pair, even with no further error. -/
theorem postprocess (base : X → B) (g : B → C) (x z : X) :
    (base x, g (base x)) = (base z, g (base z)) ↔ base x = base z := by
  constructor
  · exact fun h => congrArg Prod.fst h
  · exact fun h => by rw [h]

def Reads (base : X → B) (p : I → X → ℝ) (e : I → ℝ) (use : I → Prop)
    (x : X) (y : B × (I → ℝ)) : Prop :=
  base x = y.1 ∧ ∀ i, use i → |p i x - y.2 i| ≤ e i

def Covers (base : X → B) (p : I → X → ℝ) (e : I → ℝ) (use : I → Prop)
    (T : X → ℝ) (δ : ℝ) : Prop :=
  ∀ x z, base x = base z → 2*δ < |T x - T z| →
    ∃ i, use i ∧ 2*e i < |p i x - p i z|

/-- A pair admits a common record iff all selected closed error intervals overlap.
The construction uses their midpoints, including at the boundary of overlap. -/
theorem overlap (base : X → B) (p : I → X → ℝ) (e : I → ℝ) (use : I → Prop)
    (x z : X) :
    (∃ y, Reads base p e use x y ∧ Reads base p e use z y) ↔
      base x = base z ∧ ∀ i, use i → |p i x - p i z| ≤ 2*e i := by
  constructor
  · rintro ⟨y, ⟨hx, px⟩, ⟨hz, pz⟩⟩
    refine ⟨hx.trans hz.symm, ?_⟩
    intro i hi
    obtain ⟨a,b⟩ := abs_le.mp (px i hi)
    obtain ⟨c,d⟩ := abs_le.mp (pz i hi)
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rintro ⟨hb,h⟩
    refine ⟨(base x, fun i => (p i x + p i z)/2), ⟨rfl, ?_⟩, ⟨hb.symm, ?_⟩⟩
    all_goals
      intro i hi
      obtain ⟨a,b⟩ := abs_le.mp (h i hi)
      dsimp
      exact abs_le.mpr ⟨by linarith, by linarith⟩

theorem optimal_iff (base : X → B) (p : I → X → ℝ) (e : I → ℝ) (use : I → Prop)
    (T : X → ℝ) (δ : ℝ) :
    Achieves (Reads base p e use) T δ ↔
      ∀ x z, base x = base z → (∀ i, use i → |p i x - p i z| ≤ 2*e i) →
        |T x - T z| ≤ 2*δ := by
  rw [scalar_iff]
  constructor
  · intro h x z hb hs
    obtain ⟨y,hx,hz⟩ := (overlap base p e use x z).mpr ⟨hb,hs⟩
    exact h x z y hx hz
  · intro h x z y hx hz
    obtain ⟨hb,hs⟩ := (overlap base p e use x z).mp ⟨y,hx,hz⟩
    exact h x z hb hs

theorem cover_iff (base : X → B) (p : I → X → ℝ) (e : I → ℝ) (use : I → Prop)
    (T : X → ℝ) (δ : ℝ) :
    Achieves (Reads base p e use) T δ ↔ Covers base p e use T δ := by
  rw [optimal_iff]
  constructor
  · intro h x z hb hbad
    by_contra hn
    exact (not_lt_of_ge (h x z hb (fun i hi =>
      le_of_not_gt (fun hgt => hn ⟨i,hi,hgt⟩)))) hbad
  · intro h x z hb hs
    apply le_of_not_gt
    intro hbad
    obtain ⟨i,hi,hgt⟩ := h x z hb hbad
    exact (not_lt_of_ge (hs i hi)) hgt

/-- A finite-menu budget decision, including the infeasible case. -/
theorem budget_iff (base : X → B) (p : I → X → ℝ) (e cost : I → ℝ)
    (T : X → ℝ) (δ budget : ℝ) :
    (∃ S : Finset I, (∑ i ∈ S, cost i) ≤ budget ∧
      Achieves (Reads base p e (· ∈ S)) T δ) ↔
    (∃ S : Finset I, (∑ i ∈ S, cost i) ≤ budget ∧
      Covers base p e (· ∈ S) T δ) := by
  simp only [cover_iff]

end Theory

namespace Plate

/-! A normalized 40 × 20 plate. r = rational patch, m = piecewise affine roof.
    The variable a is the true maximum dip. The facts below prove this interpretation. -/
inductive Family | r | m
  deriving DecidableEq

def Allowed : Family → ℝ → Prop
  | .r, a => 13/40 ≤ a ∧ a ≤ 2/5
  | .m, a => 1/2 ≤ a ∧ a ≤ 3/5

structure Part where
  k : Family
  a : ℝ
  valid : Allowed k a

def bump (u : ℝ) := 4*u*(1-u)
def den (a u : ℝ) := 10*a-3 + (4-10*a)*bump u
def rational (a u v : ℝ) := a*bump u*bump v / den a u
def mesh (a u v : ℝ) := min (min (6/5*u) (6/5*(1-u))) (min (2*a*v) (2*a*(1-v)))
def dip (x : Part) (u v : ℝ) : ℝ :=
  match x.k with
  | .r => rational x.a u v
  | .m => mesh x.a u v

def target (x : Part) := 2 - x.a
def samples (x : Part) := (dip x (1/4) (1/2), dip x (3/4) (1/2))
def outputDip (x : Part) := mesh (samples x).1
def unitI (u : ℝ) := 0 ≤ u ∧ u ≤ 1

theorem bump_bounds {u : ℝ} (hu : unitI u) : 0 ≤ bump u ∧ bump u ≤ 1 := by
  rcases hu with ⟨h0,h1⟩
  unfold bump
  exact ⟨mul_nonneg (by positivity) (sub_nonneg.mpr h1), by nlinarith [sq_nonneg (2*u-1)]⟩

/-- Cubic Bernstein coefficients of D; the same row is repeated in v. -/
def cubic (w z u : ℝ) :=
  w*(1-u)^3 + 3*z*u*(1-u)^2 + 3*z*u^2*(1-u) + w*u^3

theorem weights {a : ℝ} (ha : Allowed .r a) (u : ℝ) :
    0 < 10*a-3 ∧ 0 < 10*a-3 + 4*(4-10*a)/3 ∧
    den a u = cubic (10*a-3) (10*a-3 + 4*(4-10*a)/3) u := by
  rcases ha with ⟨l,h⟩
  refine ⟨by linarith, by linarith, ?_⟩
  unfold den cubic bump
  ring

theorem rational_bounds {a u v : ℝ} (ha : Allowed .r a) (hu : unitI u) (hv : unitI v) :
    0 ≤ rational a u v ∧ rational a u v ≤ a := by
  obtain ⟨la,ra⟩ := ha
  obtain ⟨su,tu⟩ := bump_bounds hu
  obtain ⟨sv,tv⟩ := bump_bounds hv
  have pa : 0 < a := by linarith
  have pos : 0 < den a u := by
    unfold den
    exact add_pos_of_pos_of_nonneg (by linarith) (mul_nonneg (by linarith) su)
  have sd : bump u ≤ den a u := by
    unfold den
    nlinarith [mul_nonneg (show 0 ≤ 10*a-3 by linarith) (sub_nonneg.mpr tu)]
  unfold rational
  refine ⟨by positivity, (div_le_iff₀ pos).mpr ?_⟩
  calc
    _ ≤ a*bump u * 1 := mul_le_mul_of_nonneg_left tv (by positivity)
    _ ≤ _ := by rw [mul_one]; exact mul_le_mul_of_nonneg_left sd pa.le

theorem mesh_bounds {a u v : ℝ} (ha : 0 ≤ a) (hu : unitI u) (hv : unitI v) :
    0 ≤ mesh a u v ∧ mesh a u v ≤ a := by
  rcases hu with ⟨hu,hu'⟩
  rcases hv with ⟨hv,hv'⟩
  have pu := sub_nonneg.mpr hu'
  have pv := sub_nonneg.mpr hv'
  unfold mesh
  constructor
  · exact le_min (le_min (by positivity) (by positivity)) (le_min (by positivity) (by positivity))
  · apply le_trans (min_le_right _ _)
    rcases le_total (2*a*v) a with h|h
    · exact (min_le_left _ _).trans h
    · exact (min_le_right _ _).trans (by linarith)

theorem mesh_mid {a : ℝ} (ha : a ≤ 3/5) :
    mesh a (1/2) (1/2) = a := by
  have h1 : (2:ℝ)*a*(1/2) = a := by ring
  have h2 : (2:ℝ)*a*(1-1/2) = a := by ring
  unfold mesh
  rw [h1,h2,min_self,min_eq_right (le_min (by linarith) (by linarith))]

theorem true_minimum (x : Part) :
    (∀ u v, unitI u → unitI v → target x ≤ 2 - dip x u v) ∧
    2 - dip x (1/2) (1/2) = target x := by
  rcases x with ⟨k,a,ha⟩
  cases k
  · constructor
    · intro u v hu hv
      exact sub_le_sub_left (rational_bounds ha hu hv).2 2
    · change 2 - rational a (1/2) (1/2) = 2-a
      have s : bump (1/2) = 1 := by norm_num [bump]
      have d : den a (1/2) = 1 := by unfold den; rw [s]; ring
      rw [rational,s,d,mul_one,mul_one,div_one]
  · obtain ⟨l,h⟩ := ha
    constructor
    · intro u v hu hv
      exact sub_le_sub_left (mesh_bounds (a:=a) (by linarith) hu hv).2 2
    · change 2 - mesh a (1/2) (1/2) = 2-a
      rw [mesh_mid h]

theorem same_export (x : Part) : samples x = (3/10,3/10) := by
  rcases x with ⟨k,a,ha⟩
  cases k
  · obtain ⟨l,h⟩ := ha
    have pa : 0 < a := by linarith
    have eval : ∀ u, bump u = 3/4 → rational a u (1/2) = 3/10 := by
      intro u hu
      have hd : den a u = 5*a/2 := by unfold den; rw [hu]; ring
      rw [rational,hd,hu,show bump (1/2) = 1 by norm_num [bump]]
      field_simp
      ring
    exact Prod.ext (eval _ (by norm_num [bump])) (eval _ (by norm_num [bump]))
  · obtain ⟨l,h⟩ := ha
    change (mesh a (1/4) (1/2), mesh a (3/4) (1/2)) = _
    have eq1 : min ((6:ℝ)/5*(1/4)) (6/5*(1-1/4)) = 3/10 := by norm_num
    have eq2 : min ((6:ℝ)/5*(3/4)) (6/5*(1-3/4)) = 3/10 := by norm_num
    have eq3 : (3:ℝ)/10 ≤ min (2*a*(1/2)) (2*a*(1-1/2)) :=
      le_min (by linarith) (by linarith)
    simp only [mesh,eq1,eq2,min_eq_left eq3]

/-- The decoded mesh itself has minimum thickness 1.70.
The bias of directly measuring this mesh is a - 0.30 on each original part. -/
theorem conversion_bias (x : Part) :
    (∀ u v, unitI u → unitI v → 17/10 ≤ 2 - outputDip x u v) ∧
    2 - outputDip x (1/2) (1/2) = 17/10 ∧
    17/10 - target x = x.a - 3/10 := by
  simp only [outputDip, same_export, target]
  refine ⟨?_, ?_, by ring⟩
  · intro u v hu hv
    have h := (mesh_bounds (a:=3/10) (by norm_num) hu hv).2
    linarith
  · rw [mesh_mid (by norm_num)]
    norm_num

inductive Site | P | Q
  deriving DecidableEq

def probe : Site → Part → ℝ
  | .P, x => dip x (1/2) (1/4)
  | .Q, x => dip x (1/2) (3/8)

def gain : Site → Family → ℝ
  | .P, .r => 3/4
  | .Q, .r => 15/16
  | .P, .m => 1/2
  | .Q, .m => 3/4

theorem probe_eq (i : Site) (x : Part) : probe i x = gain i x.k * x.a := by
  rcases x with ⟨k,a,ha⟩
  cases k
  · have h : bump (1/2) = 1 := by norm_num [bump]
    have hd : den a (1/2) = 1 := by unfold den; rw [h]; ring
    cases i <;> simp only [probe,dip,rational,gain,hd,h,div_one] <;> unfold bump <;> ring
  · obtain ⟨l,h⟩ := ha
    cases i <;> simp only [probe,dip,mesh,gain] <;>
      rw [min_eq_right (le_min ((min_le_left _ _).trans (by linarith))
        ((min_le_left _ _).trans (by linarith))), min_eq_left (by linarith)] <;> ring

-- End of geometry

/-! Three information regimes. The original file determines the exact shape.
The reduced record retains the two samples, with or without a family bit. -/

def record (tag : Bool) (x : Part) :=
  (samples x, if tag then some x.k else none)

def selected (p q : Bool) : Site → Prop
  | .P => p = true
  | .Q => q = true

def feasible (tag p q : Bool) (δ : ℝ) : Prop :=
  Achieves (Reads (record tag) probe (fun _ => 1/200) (selected p q)) target δ

def indist (tag p q : Bool) (x z : Part) : Prop :=
  (tag = true → x.k = z.k) ∧
  (p = true → |gain .P x.k * x.a - gain .P z.k * z.a| ≤ 1/100) ∧
  (q = true → |gain .Q x.k * x.a - gain .Q z.k * z.a| ≤ 1/100)

theorem test (tag p q : Bool) (δ : ℝ) :
    feasible tag p q δ ↔ ∀ x z, indist tag p q x z → |x.a-z.a| ≤ 2*δ := by
  rw [feasible, optimal_iff]
  have hb (x z : Part) : record tag x = record tag z ↔ (tag = true → x.k = z.k) := by
    cases tag <;> simp [record, same_export]
  have ht (x z : Part) : |target x-target z| = |x.a-z.a| := by
    unfold target
    rw [show (2-x.a)-(2-z.a) = -(x.a-z.a) by ring, abs_neg]
  have he : (2:ℝ)*(1/200) = 1/100 := by norm_num
  simp only [hb, he, ht, probe_eq]
  constructor
  · rintro h x z ⟨hk,hp,hq⟩
    exact h x z hk (by intro i; cases i; exact hp; exact hq)
  · intro h x z hk hs
    exact h x z ⟨hk, hs .P, hs .Q⟩

/-- Exact minimax radius. Arguments specify availability of the family bit, P, Q. -/
def radius (tag p q : Bool) : ℝ :=
  if q then
    if tag || p then 1/150 else 17/300
  else if p then
    if tag then 1/100 else 8/75
  else if tag then 1/20 else 11/80

set_option maxHeartbeats 2400000 in
theorem upper (tag p q : Bool) : feasible tag p q (radius tag p q) := by
  rw [test]
  rintro ⟨k,a,ha⟩ ⟨l,b,hb⟩ h
  cases k <;> cases l <;> cases tag <;> cases p <;> cases q <;>
    simp [indist, gain, radius, abs_le] at h ⊢ <;>
    obtain ⟨la,ua⟩ := ha <;> obtain ⟨lb,ub⟩ := hb <;>
    constructor <;> linarith

def rPart (a : ℝ) (h : 13/40 ≤ a ∧ a ≤ 2/5) : Part := ⟨.r, a, h⟩
def mPart (a : ℝ) (h : 1/2 ≤ a ∧ a ≤ 3/5) : Part := ⟨.m, a, h⟩

/- Explicit lower witnesses for every menu. Equalities at the noise limit matter. -/
set_option maxHeartbeats 1200000 in
theorem witness (tag p q : Bool) :
    ∃ x z, indist tag p q x z ∧ |x.a-z.a| = 2 * radius tag p q := by
  cases tag <;> cases p <;> cases q
  · refine ⟨rPart (13/40) (by norm_num), mPart (3/5) (by norm_num), ?_⟩
    norm_num [indist, radius, rPart, mPart, gain, abs_of_neg]
  · refine ⟨rPart (2/5) (by norm_num), mPart (77/150) (by norm_num), ?_⟩
    norm_num [indist, radius, rPart, mPart, gain, abs_of_neg]
  · refine ⟨rPart (29/75) (by norm_num), mPart (3/5) (by norm_num), ?_⟩
    norm_num [indist, radius, rPart, mPart, gain, abs_of_neg]
  · refine ⟨mPart (1/2) (by norm_num), mPart (77/150) (by norm_num), ?_⟩
    norm_num [indist, radius, mPart, gain, abs_of_neg]
  · refine ⟨mPart (1/2) (by norm_num), mPart (3/5) (by norm_num), ?_⟩
    norm_num [indist, radius, mPart, gain, abs_of_neg]
  · refine ⟨mPart (1/2) (by norm_num), mPart (77/150) (by norm_num), ?_⟩
    norm_num [indist, radius, mPart, gain, abs_of_neg]
  · refine ⟨mPart (1/2) (by norm_num), mPart (13/25) (by norm_num), ?_⟩
    norm_num [indist, radius, mPart, gain, abs_of_neg]
  · refine ⟨mPart (1/2) (by norm_num), mPart (77/150) (by norm_num), ?_⟩
    norm_num [indist, radius, mPart, gain, abs_of_neg]

/-- Exact threshold for every real tolerance, over every estimator. -/
theorem sharp_table (tag p q : Bool) (δ : ℝ) :
    feasible tag p q δ ↔ radius tag p q ≤ δ := by
  constructor
  · intro hf
    obtain ⟨x,z,h,e⟩ := witness tag p q
    have h' := (test tag p q δ).mp hf x z h
    linarith
  · intro le
    rw [test]
    intro x z h
    have h' := (test tag p q _).mp (upper tag p q) x z h
    linarith

def price (p q : Bool) : ℕ := (if p then 1 else 0) + (if q then 1 else 0)

theorem cost_at_10um (tag : Bool) (budget : ℕ) :
    (∃ p q, feasible tag p q (1/100) ∧ price p q ≤ budget) ↔
      (if tag then 1 else 2) ≤ budget := by
  cases tag <;> norm_num [Bool.exists_bool, sharp_table, radius, price]
  omega

/-- Full information can be the original height function, without a family label. -/
theorem source_exact : Achieves (fun x g => dip x = g) target 0 := by
  refine ⟨fun g => 2 - g (1/2) (1/2), ?_⟩
  rintro x _ rfl
  change |(2 - dip x (1/2) (1/2)) - target x| ≤ 0
  rw [(true_minimum x).2, sub_self, abs_zero]

/-- Holding the samples fixed and restricting the prior to rational surfaces. -/
theorem rational_only (δ : ℝ) :
    Achieves (fun (x : Part) y => x.k = .r ∧ samples x = y) target δ ↔ 3/80 ≤ δ := by
  rw [scalar_iff]
  constructor
  · intro h
    have e := h (rPart (13/40) (by norm_num)) (rPart (2/5) (by norm_num)) (3/10,3/10)
      ⟨rfl, same_export _⟩ ⟨rfl, same_export _⟩
    norm_num [target,rPart] at e
    linarith
  · rintro d ⟨k,a,ha⟩ ⟨l,b,hb⟩ _ ⟨hk,_⟩ ⟨hl,_⟩
    change k = .r at hk
    change l = .r at hl
    subst k
    subst l
    obtain ⟨la,ua⟩ := ha
    obtain ⟨lb,ub⟩ := hb
    simp only [target,abs_le]
    constructor <;> linarith

end Plate

namespace Plate

/-- A constructive optimal decoder for P and Q with the family bit erased. -/
def decode (p q : ℝ) := if 4*q-5*p ≤ 1/10 then 2-16*q/15 else 2-4*q/3

theorem decoder_bound (x : Part) (p q : ℝ)
    (hp : |probe .P x - p| ≤ 1/200) (hq : |probe .Q x - q| ≤ 1/200) :
    |decode p q - target x| ≤ 1/150 := by
  rw [probe_eq,abs_le] at hp hq
  rcases x with ⟨k,a,ha⟩
  cases k <;> simp only [gain, target, decode] at hp hq ⊢
  · rw [if_pos (by linarith),abs_le]
    constructor <;> linarith
  · obtain ⟨l,h⟩ := ha
    rw [if_neg (by linarith),abs_le]
    constructor <;> linarith

/-! Closing the family under convex mixtures of complete height fields.
We use Mathlib's actual convexHull. The maximizer is shared, so mixing
the fields also mixes their extreme values. -/
abbrev Surface := ℝ → ℝ → ℝ
def mid (f : Surface) := f (1/2) (1/2)
def atP (f : Surface) := f (1/2) (1/4)
def atQ (f : Surface) := f (1/2) (3/8)
def hull : Set Surface := convexHull ℝ (Set.range dip)

def law (f : Surface) : Prop :=
  mid f = -2*atP f + 8/3*atQ f ∧
  ∀ u v, unitI u → unitI v → f u v ≤ mid f

theorem mid_eq (x : Part) : mid (dip x) = x.a := by
  have h := (true_minimum x).2
  unfold target at h
  unfold mid
  linarith

theorem in_law (x : Part) : law (dip x) := by
  refine ⟨?_, ?_⟩
  · change mid (dip x) = -2*probe .P x + 8/3*probe .Q x
    rw [mid_eq, probe_eq, probe_eq]
    cases x.k <;> simp only [gain] <;> ring
  · intro u v hu hv
    have h := (true_minimum x).1 u v hu hv
    unfold target at h
    rw [mid_eq]
    linarith

theorem hull_law {f : Surface} (hf : f ∈ hull) : law f := by
  refine mem_convexHull_iff.mp hf {g | law g} ?_ ?_
  · rintro _ ⟨x,rfl⟩
    exact in_law x
  · intro g hg h hh t s ht hs hts
    change law g at hg
    change law h at hh
    change law (t • g + s • h)
    constructor
    · change t * mid g + s * mid h =
        -2*(t*atP g + s*atP h) + 8/3*(t*atQ g + s*atQ h)
      rw [hg.1, hh.1]
      ring
    · intro u v hu hv
      exact add_le_add (mul_le_mul_of_nonneg_left (hg.2 u v hu hv) ht)
        (mul_le_mul_of_nonneg_left (hh.2 u v hu hv) hs)

def hullObs (f : Surface) (y : ℝ × ℝ) : Prop :=
  f ∈ hull ∧ |atP f - y.1| ≤ 1/200 ∧ |atQ f - y.2| ≤ 1/200

def r0 := rPart (2/5) (by norm_num)
def m0 := mPart (27/50) (by norm_num)
def blend (t : ℝ) : Surface := t • dip r0 + (1-t) • dip m0

theorem blend_data (t : ℝ) (ht : unitI t) :
    blend t ∈ hull ∧ mid (blend t) = t*(2/5) + (1-t)*(27/50) ∧
    atP (blend t) = t*(3/10) + (1-t)*(27/100) ∧
    atQ (blend t) = t*(3/8) + (1-t)*(81/200) := by
  have h (x : Part) : dip x ∈ hull := subset_convexHull ℝ _ ⟨x,rfl⟩
  refine ⟨(convex_convexHull ℝ (Set.range dip)) (h r0) (h m0) ht.1
    (sub_nonneg.mpr ht.2) (by ring), ?_, ?_, ?_⟩
  · change t*mid (dip r0) + (1-t)*mid (dip m0) = _
    rw [mid_eq,mid_eq]
    rfl
  · change t*probe .P r0 + (1-t)*probe .P m0 = _
    rw [probe_eq,probe_eq]
    norm_num [r0,m0,gain,rPart,mPart]
  · change t*probe .Q r0 + (1-t)*probe .Q m0 = _
    rw [probe_eq,probe_eq]
    norm_num [r0,m0,gain,rPart,mPart]

theorem affine_upper (f : Surface) (p q : ℝ) (hf : law f)
    (hp : |atP f - p| ≤ 1/200) (hq : |atQ f - q| ≤ 1/200) :
    |(2+2*p-8/3*q) - (2-mid f)| ≤ 7/300 := by
  rw [abs_le] at hp hq ⊢
  constructor <;> linarith [hf.1]

/-- Convexifying the geometry changes the best error from 1/150 to 7/300. -/
theorem hull_sharp (δ : ℝ) :
    Achieves hullObs (fun f => 2-mid f) δ ↔ 7/300 ≤ δ := by
  constructor
  · intro h
    have h1 := blend_data (2/3) (by norm_num [unitI])
    have h2 := blend_data (1/3) (by norm_num [unitI])
    have hx : hullObs (blend (2/3)) (57/200,39/100) := by
      refine ⟨h1.1, ?_⟩
      rw [h1.2.2.1,h1.2.2.2]
      norm_num
    have hz : hullObs (blend (1/3)) (57/200,39/100) := by
      refine ⟨h2.1, ?_⟩
      rw [h2.2.2.1,h2.2.2.2]
      norm_num
    have b := (abs_le.mp ((scalar_iff _ _ _).mp h _ _ _ hx hz)).2
    rw [h1.2.1,h2.2.1] at b
    linarith
  · intro hd
    exact ⟨fun y => 2+2*y.1-8/3*y.2, fun f y h =>
      (affine_upper f y.1 y.2 (hull_law h.1) h.2.1 h.2.2).trans hd⟩

/-- Even on the original union, restricting to one affine decoder costs the same
as convexification. The four inequalities below are genuine original states. -/
theorem affine_lower (c s t δ : ℝ)
    (h : ∀ x p q, |probe .P x - p| ≤ 1/200 → |probe .Q x - q| ≤ 1/200 →
      |(c+s*p+t*q)-target x| ≤ δ) : 7/300 ≤ δ := by
  have hr := h r0 (59/200) (19/50)
    (by rw [probe_eq]; norm_num [r0,rPart,gain])
    (by rw [probe_eq]; norm_num [r0,rPart,gain])
  have hr' := h r0 (61/200) (37/100)
    (by rw [probe_eq]; norm_num [r0,rPart,gain])
    (by rw [probe_eq]; norm_num [r0,rPart,gain])
  have hm := h m0 (53/200) (41/100)
    (by rw [probe_eq]; norm_num [m0,mPart,gain])
    (by rw [probe_eq]; norm_num [m0,mPart,gain])
  have hm' := h m0 (55/200) (2/5)
    (by rw [probe_eq]; norm_num [m0,mPart,gain])
    (by rw [probe_eq]; norm_num [m0,mPart,gain])
  simp only [abs_le,target,r0,m0,rPart,mPart] at hr hr' hm hm'
  linarith

end Plate
-- End of comparison

namespace Zones

/-! A finite family of possible feature activations. A query can be a material
test in a candidate hole or an edit parameter triggering a suppressed feature.
No assertion about the implementation of any CAD kernel is assumed. -/
variable {n : ℕ} {Q : Type*}

def traceAt (region : Fin n → Q → Prop) (S : Finset Q) : Option (Fin n) → Q → Prop
  | none, _ => False
  | some i, q => q ∈ S ∧ region i q

/-- The decision only asks if a feature exists. Identifying its index is not required. -/
def detects (region : Fin n → Q → Prop) (S : Finset Q) : Prop :=
  ∃ answer : (Q → Prop) → Prop, ∀ x, answer (traceAt region S x) ↔ x ≠ none

theorem detects_iff (region : Fin n → Q → Prop) (S : Finset Q) :
    detects region S ↔ ∀ i, ∃ q ∈ S, region i q := by
  constructor
  · rintro ⟨answer,ok⟩ i
    by_contra miss
    have he : traceAt region S (some i) = traceAt region S none := by
      funext q
      apply propext
      exact ⟨fun h => miss ⟨q,h⟩,fun h => False.elim h⟩
    have yes := (ok (some i)).mpr (by simp)
    rw [he] at yes
    exact ((ok none).mp yes) rfl
  · intro hit
    refine ⟨fun y => ∃ q, y q, ?_⟩
    rintro (_|i)
    · simp [traceAt]
    · exact ⟨fun _ => by simp, fun _ => hit i⟩

/-- For disjoint nonempty regions, existence detection costs exactly n queries. -/
theorem disjoint_cost (region : Fin n → Q → Prop)
    (apart : ∀ i j q, region i q → region j q → i = j)
    (inhabited : ∀ i, ∃ q, region i q) (budget : ℕ) :
    (∃ S : Finset Q, detects region S ∧ S.card ≤ budget) ↔ n ≤ budget := by
  classical
  constructor
  · rintro ⟨S,yes,hb⟩
    have h := (detects_iff region S).mp yes
    let f : Fin n → S := fun i => ⟨(h i).choose, (h i).choose_spec.1⟩
    have good (i : Fin n) : region i (f i) := (h i).choose_spec.2
    have inj : Function.Injective f := by
      intro i j eq
      exact apart i j (f j) (eq ▸ good i) (good j)
    have c := Fintype.card_le_of_injective f inj
    rw [Fintype.card_fin,Fintype.card_coe] at c
    exact c.trans hb
  · intro hb
    let f : Fin n → Q := fun i => (inhabited i).choose
    refine ⟨Finset.univ.image f, (detects_iff _ _).mpr ?_, ?_⟩
    · exact fun i => ⟨f i, Finset.mem_image_of_mem _ (Finset.mem_univ i),
        (inhabited i).choose_spec⟩
    · exact Finset.card_image_le.trans (by simpa using hb)

end Zones
-- End of zones

end Recovery
end

/- Dependencies for the statements in the report. -/
#print axioms Recovery.scalar_iff
#print axioms Recovery.conversion_split
#print axioms Recovery.postprocess
#print axioms Recovery.overlap
#print axioms Recovery.optimal_iff
#print axioms Recovery.cover_iff
#print axioms Recovery.budget_iff
#print axioms Recovery.Plate.bump_bounds
#print axioms Recovery.Plate.weights
#print axioms Recovery.Plate.rational_bounds
#print axioms Recovery.Plate.mesh_bounds
#print axioms Recovery.Plate.mesh_mid
#print axioms Recovery.Plate.true_minimum
#print axioms Recovery.Plate.same_export
#print axioms Recovery.Plate.conversion_bias
#print axioms Recovery.Plate.probe_eq
#print axioms Recovery.Plate.test
#print axioms Recovery.Plate.upper
#print axioms Recovery.Plate.witness
#print axioms Recovery.Plate.sharp_table
#print axioms Recovery.Plate.cost_at_10um
#print axioms Recovery.Plate.source_exact
#print axioms Recovery.Plate.rational_only
#print axioms Recovery.Plate.decoder_bound
#print axioms Recovery.Plate.mid_eq
#print axioms Recovery.Plate.in_law
#print axioms Recovery.Plate.hull_law
#print axioms Recovery.Plate.blend_data
#print axioms Recovery.Plate.affine_upper
#print axioms Recovery.Plate.hull_sharp
#print axioms Recovery.Plate.affine_lower
#print axioms Recovery.Zones.detects_iff
#print axioms Recovery.Zones.disjoint_cost
