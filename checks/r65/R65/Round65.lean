import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

open scoped BigOperators
namespace Round65

-- E[(Z²-a)(Z²-b)²] for the standard Gaussian.
theorem hermite (a b : ℝ) (hb : b^2 - 6*b + 3 = 0) :
    15 - 3*(2*b+a) + b^2 + 2*a*b - a*b^2 =
    (6-b-a)*(3-2*b+b^2) := by
  linarith [congrArg (fun t : ℝ => b*t) hb]

def cubic (v : ℝ) : ℝ := 960*v^3-1680*v^2+1036*v-225

-- Exact divided difference, not a numerical root test.
theorem slope (v w : ℝ) :
    cubic v - cubic w = (v-w)*(56 + 720*(v+w-7/6)^2 + 240*(v-w)^2) := by
  unfold cubic
  ring

theorem strictGrowth (v w : ℝ) (h : w < v) :
    cubic w + 56*(v-w) ≤ cubic v := by
  have ha := mul_nonneg (sub_nonneg.mpr h.le) (sq_nonneg (v+w-7/6))
  have hb := mul_nonneg (sub_nonneg.mpr h.le) (sq_nonneg (v-w))
  linarith [slope v w]

theorem outer (y v : ℝ) (h : 61/100 ≤ v) :
    cubic v + 56*y^2 ≤
      64*y^6 + (960*v-560)*y^4 + (2880*v^2-3360*v+1036)*y^2 + cubic v := by
  have hp : 0 ≤ 960*v-560 := by linarith
  linarith [sq_nonneg (y^3), mul_nonneg hp (sq_nonneg (y^2)), sq_nonneg ((12*v-7)*y)]

-- Exact condition certified on each non-excluded Bernstein box.
theorem multiplier (F Q E k δ : ℝ) (bk : 0 ≤ k) (uk : k ≤ 32)
    (lb : -δ ≤ F) (hδ : 0 ≤ δ) (h : 0 ≤ Q - E/100 - k*F) :
    E/100 - 32*δ ≤ Q := by
  linarith [mul_le_mul_of_nonneg_left lb bk, mul_le_mul_of_nonneg_right uk hδ]

-- Compensation for the first-order finite-layer remainder.
theorem absorb (x a t Q : ℝ)
    (h : x^2/100 - 32*(a*x*t + a*t^2) ≤ Q) :
    x^2/200 - (51200*a^2 + 32*a)*t^2 ≤ Q := by
  linarith [sq_nonneg (x - 3200*a*t)]

-- One translate of an arbitrary monomial observable. Iterate for larger shifts.
theorem telescope (f : ℕ → ℝ) (n : ℕ) :
    (∑ i ∈ Finset.range n, (f i - f (i+1))) = f 0 - f n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih]
    ring

-- If a correction telescopes in a cycle, nonuniformity forces a strict loss.
theorem period (n : ℕ) (D lin err e : ℕ → ℝ) (G : ℝ)
    (hl : ∀ i ∈ Finset.range n, err i / 100 ≤ lin i + (D i - D (i+1)))
    (hg : G < 0) (hshift : D n = D 0)
    (hlin : (∑ i ∈ Finset.range n, lin i) = G * ∑ i ∈ Finset.range n, e i)
    (hpos : 0 < ∑ i ∈ Finset.range n, err i / 100) :
    (∑ i ∈ Finset.range n, e i) < 0 := by
  have h := lt_of_lt_of_le hpos (Finset.sum_le_sum hl)
  rw [Finset.sum_add_distrib, telescope, hshift, sub_self, add_zero, hlin] at h
  by_contra hn
  exact (not_lt_of_ge (mul_nonpos_of_nonpos_of_nonneg hg.le (le_of_not_gt hn))) h

-- A scalar one-gain obstruction applies to every decoder output at the shared message.
theorem conflict (a b z ε : ℝ) (gap : 2*ε < b-a) :
    ε < z-a ∨ ε < b-z := by
  by_cases h : ε < z-a
  · exact Or.inl h
  · right
    linarith

end Round65

#print axioms Round65.hermite
#print axioms Round65.slope
#print axioms Round65.strictGrowth
#print axioms Round65.outer
#print axioms Round65.multiplier
#print axioms Round65.absorb
#print axioms Round65.telescope
#print axioms Round65.period
#print axioms Round65.conflict
