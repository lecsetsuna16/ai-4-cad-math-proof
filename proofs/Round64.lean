import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

open scoped BigOperators

namespace Round64

/-- Endpoint completion. The supplied weighted moment is of one lower degree. -/
theorem liftMoment {ι : Type} (s : Finset ι) (w f p g : ι → ℝ) (endpoint value : ℝ)
    (decomp : ∀ i ∈ s, f i = endpoint + p i * g i)
    (lower : ∑ i ∈ s, (w i * p i) * g i = value - endpoint) :
    (∑ i ∈ s, w i * f i) + (1 - ∑ i ∈ s, w i) * endpoint = value := by
  have a : ∑ i ∈ s, w i * f i =
      ∑ i ∈ s, (w i * endpoint + (w i * p i) * g i) := by
    apply Finset.sum_congr rfl
    intro i hi
    rw [decomp i hi]
    ring
  rw [a, Finset.sum_add_distrib, lower, ← Finset.sum_mul]
  ring

/-- Apply the completion identity to the monic product of the five inner roots. -/
theorem endpointSign (z left right s0 s1 : ℝ) (h0 : left < 0) (h1 : 0 < right)
    (a : (1-s0)*left = z) (b : (1-s1)*right = z) :
    (0 ≤ z → 0 ≤ 1-s1) ∧ (z ≤ 0 → 0 ≤ 1-s0) := by
  constructor
  · intro hz
    by_contra h
    have hh : 1-s1 < 0 := by linarith
    linarith [mul_neg_of_neg_of_pos hh h1]
  · intro hz
    by_contra h
    have hh : 1-s0 < 0 := by linarith
    linarith [mul_pos_of_neg_of_neg hh h0]

theorem centroid (c d u v r : ℝ) (order : c ≤ d)
    (a : 0 ≤ u) (b : 0 ≤ v) (h : 0 < u+v)
    (eq : c*u+d*v = r*(u+v)) : c ≤ r ∧ r ≤ d := by
  constructor
  · by_contra hn
    have t : r < c := by linarith
    linarith [mul_lt_mul_of_pos_right t h, mul_le_mul_of_nonneg_right order b]
  · by_contra hn
    have t : d < r := by linarith
    linarith [mul_lt_mul_of_pos_right t h, mul_le_mul_of_nonneg_right order a]

theorem shiftedBox (H p : ℝ) (h : 256 ≤ H) (hp : 0 ≤ p)
    (l : H^2 - (15/2)*H - 3 ≤ p^2) (u : p^2 ≤ H^2 + (15/2)*H + 3) :
    H-4 ≤ p ∧ p ≤ H+4 := by
  constructor
  · by_contra hn
    have z : 0 < H-4-p := by linarith
    nlinarith [mul_pos z (show 0 < H-4+p by linarith)]
  · by_contra hn
    have z : 0 < p-(H+4) := by linarith
    nlinarith [mul_pos z (show 0 < p+(H+4) by linarith)]

theorem weightedBound (W d x : ℝ) (l : 1/2 ≤ W) (h : W ≤ 65536/3)
    (hx : 0 ≤ x) : 2*W*(d+1/2-x) < 149*(W+d^2-1/4) := by
  have a := mul_nonneg (sub_nonneg.mpr l) (sub_nonneg.mpr h)
  have b := mul_nonneg (show 0 ≤ W by linarith) hx
  linarith [sq_nonneg (149*d-W)]

theorem cutoff (M u : ℝ) (hM : 300000 ≤ M) (a : 2*u ≤ M)
    (budget : 3*u*(M-u) ≤ 65536*M) : u < 23721 := by
  by_contra hn
  have h : 0 ≤ u-23721 := by linarith
  have k : 0 ≤ M-u-23721 := by linarith
  linarith [mul_nonneg h k]

def G (V r u A B : ℝ) := (V+A*B)^2+V*(u-A-B)^2+2*V*(V-r)

theorem centralLower (V r u A B : ℝ)
    (h : 0 ≤ V) (k : 0 ≤ V-2*r-u^2) :
    (V+A^2)*(V+B^2) ≤ 6*G V r u A B := by
  have h1 := mul_nonneg h (sq_nonneg (A+B))
  have h2 := mul_nonneg h (sq_nonneg (A+B-2*u))
  have h3 := mul_nonneg h k
  unfold G
  linarith [sq_nonneg (A*B+2*V), sq_nonneg (V+A*B)]

theorem ratioBound (T S num den : ℝ) (ht : 0 < T)
    (h : 21845*S ≤ 3*T) (a : num ≤ 515/2*(T+S)) (b : T-S ≤ den) :
    num < 2576/10 * den := by
  linarith

theorem rayleigh (t v r x a b c : ℝ) :
    let N := 2*v*(v-r)
    let J := t*(t-x)-v
    t*J * (t*(a^2+v*b^2+N*c^2) -
      (2*v*a*b+x*v*b^2+2*N*b*c+2*x*N*c^2)) =
    J*(t*a-v*b)^2 + v*(J*b-2*t*(v-r)*c)^2 +
      t*N*((t-2*x)*J-2*t*(v-r))*c^2 := by
  dsimp only
  ring

end Round64

#print axioms Round64.liftMoment
#print axioms Round64.endpointSign
#print axioms Round64.centroid
#print axioms Round64.shiftedBox
#print axioms Round64.weightedBound
#print axioms Round64.cutoff
#print axioms Round64.centralLower
#print axioms Round64.ratioBound
#print axioms Round64.rayleigh
