import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Summary44
set_option autoImplicit false

def gap (a b c u v t : ℝ) : ℝ :=
  2*a*u + 2*b*v-u^2-v^2-c-t*(1+a*u+b*v)

theorem completeSquare (a b c u v t : ℝ) :
    gap a b c u v t =
    (1-t/2)^2*(a^2+b^2)-c-t -
       ((u-(1-t/2)*a)^2+(v-(1-t/2)*b)^2) := by
  unfold gap
  ring

theorem ratio (a b c u v t : ℝ) (p : 0 < 1+a*u+b*v) :
    5 + (2*a*u + 2*b*v-u^2-v^2-c)/(1+a*u+b*v) ≤ 5+t ↔
     gap a b c u v t ≤ 0 := by
  unfold gap
  rw [add_le_add_iff_left, div_le_iff₀ p, sub_nonpos]

theorem openDisk (a b c u v : ℝ) :
    0 < gap a b c u v 0 ↔ (u-a)^2+(v-b)^2 < a^2+b^2-c := by
  rw [completeSquare]
  simp only [zero_div,sub_zero,one_pow,one_mul,sub_pos]

theorem stripCrossing (x y u : ℝ) :
    2*((x+y)/2)*u-u^2-x*y=(u-x)*(y-u) := by ring

/-- If a relaxed vertex strictly violates one physical-position inequality, then
    even an excluded vertex has a feasible strict witness along the anchor ray. -/
theorem strictMix (x y : ℝ) (hx : 0 < x) (hy : y ≤ 0) :
    ∃ t : ℝ, 0<t ∧ t<1 ∧ 0 < (1-t)*x+t*y := by
  have h : 0 < 2*(x-y) := by linarith
  let t := x/(2*(x-y))
  have a : 0<t := div_pos hx h
  have b : t<1 := (div_lt_iff₀ h).2 (by linarith)
  have e : t*(2*(x-y))=x := div_mul_cancel₀ x h.ne'
  exact ⟨t,a,b,by nlinarith [e]⟩

variable {Z I Q : Type}

inductive Hull (mix : ℝ → Z → Z → Z) (base : Z → Prop) : Z → Prop
 | seed (x : Z) (h : base x) : Hull mix base x
 | combine (t : ℝ) (a : 0 ≤ t) (b : t ≤ 1) {x y : Z}
     (h : Hull mix base x) (g : Hull mix base y) : Hull mix base (mix t x y)

theorem affineHull (mix : ℝ → Z → Z → Z) (base : Z → Prop) (f : Z → ℝ)
    (lin : ∀ t x y, f (mix t x y) = (1-t)*f x+t*f y)
    (onSeeds : ∀ x, base x → f x ≤ 0) (z : Z) (hz : Hull mix base z) :
    f z ≤ 0 := by
  induction hz with
  | seed x h => exact onSeeds x h
  | combine t a b _ _ ix iy =>
    rw [lin]
    exact add_nonpos (mul_nonpos_of_nonneg_of_nonpos (by linarith) ix)
      (mul_nonpos_of_nonneg_of_nonpos a iy)

/-- S is an arbitrary retained subset. v ranges over the global candidate vertex list.
    No witness may silently be an excluded endpoint. Generated and ray are explicit
    geometric obligations; the family of admissible test points Q may be infinite. -/
theorem exactCuts (mix : ℝ → Z → Z → Z) (ok vertex : Z → Prop) (keep : I → Prop)
    (hit : I → Z → Prop) (f : Q → Z → ℝ) (anchor : Z)
    (lin : ∀ q t x y, f q (mix t x y) = (1-t)*f q x+t*f q y)
    (slack : ∀ q, f q anchor ≤ 0)
    (generated : ∀ z, ok z → (∀ i, keep i → ¬hit i z) →
      Hull mix (fun v => vertex v ∧ ∀ i, keep i → ¬hit i v) z)
    (ray : ∀ v, vertex v → (∀ i, keep i → ¬hit i v) →
      ∀ t : ℝ, 0<t → t<1 → ok (mix t v anchor) ∧
      ∀ i, keep i → ¬hit i (mix t v anchor)) :
    (∀ z, ok z → (∀ i, keep i → ¬hit i z) → ∀ q, f q z ≤ 0) ↔
    ∀ v, vertex v → (∃ q, 0 < f q v) → ∃ i, keep i ∧ hit i v := by
  classical
  constructor
  · intro safe v hv hq
    obtain ⟨q,hq⟩ := hq
    by_contra h
    have none : ∀ i, keep i → ¬hit i v := fun i k r => h ⟨i,k,r⟩
    obtain ⟨t,ht,hu,hb⟩ := strictMix _ _ hq (slack q)
    have w := ray v hv none t ht hu
    have g := safe _ w.1 w.2 q
    rw [lin] at g
    exact (not_lt_of_ge g) hb
  · intro cover z allowed retained q
    refine affineHull mix _ (f q) (lin q) ?_ z (generated z allowed retained)
    intro v hv
    apply le_of_not_gt
    intro fail
    obtain ⟨i,paid,cut⟩ := cover v hv.1 ⟨q,fail⟩
    exact hv.2 i paid cut

theorem repair (s t x y : ℝ) (hs : 0<s) (ht : 0≤t) (hx : x≤t) (hy : y≤ -s) :
    (1-t/(s+t))*x+(t/(s+t))*y ≤ 0 := by
  have d : 0<s+t := by linarith
  have h : 0 ≤ t/(s+t) := div_nonneg ht d.le
  have k : t/(s+t) ≤ 1 := (div_le_iff₀ d).mpr (by linarith)
  have p := mul_le_mul_of_nonneg_left hx (show 0 ≤ 1-t/(s+t) by linarith)
  have q := mul_le_mul_of_nonneg_left hy h
  have e := div_mul_cancel₀ t d.ne'
  nlinarith [p,q,e]

theorem triple (x y z : ℝ) (h : 0 < 6*x + 5*y + 5*z) :
    0 < x ∨ 0 < y ∨ 0 < z := by
  by_cases a : 0 < x
  · exact Or.inl a
  by_cases b : 0 < y
  · exact Or.inr (Or.inl b)
  exact Or.inr (Or.inr (by linarith))

theorem prefixMerge (d e s : I → ℕ) :
    (∀ i, max (d i) (e i) ≤ s i) ↔ ((∀ i, d i ≤ s i) ∧ (∀ i, e i ≤ s i)) := by
  constructor
  · intro h
    exact ⟨fun i => (max_le_iff.mp (h i)).1, fun i => (max_le_iff.mp (h i)).2⟩
  · rintro ⟨a,b⟩ i
    exact max_le (a i) (b i)

end Summary44
#print axioms Summary44.completeSquare
#print axioms Summary44.ratio
#print axioms Summary44.openDisk
#print axioms Summary44.stripCrossing
#print axioms Summary44.strictMix
#print axioms Summary44.affineHull
#print axioms Summary44.exactCuts
#print axioms Summary44.repair
#print axioms Summary44.triple
#print axioms Summary44.prefixMerge
