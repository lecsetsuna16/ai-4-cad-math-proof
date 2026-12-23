import Even31
namespace Cracks33
open Even31
set_option autoImplicit false
theorem zero (x : ℝ) : rnd (8*x) = 0 ↔ -1/16 ≤ x ∧ x ≤ 1/16 := by
  rw [spec]
  constructor
  · intro h
    obtain ⟨l,r⟩ := edges h
    norm_num at l r
    constructor <;> linarith
  · intro h
    right
    norm_num
    constructor <;> linarith

theorem strip {s : ℝ} (p : 0 ≤ s) (q : s ≤ 1) :
    (∃ u v : ℝ, |u| ≤ 1 ∧ |v| ≤ 1 ∧ |u+v| ≤ 1/32 ∧
      rnd (8*(s+2*u+v)) = 0 ∧ rnd (8*(s^2-u-2*v)) = 0) ↔
    s*(1-s) ≤ 7/32 := by
  constructor
  · rintro ⟨u,v,_,_,m,a,b⟩
    linarith [(abs_le.mp m).1, ((zero _).mp a).2, ((zero _).mp b).1]
  · intro e
    have r := mul_nonneg p (sub_nonneg.mpr q)
    have w : 0 ≤ s^2 := sq_nonneg _
    let d : ℝ := -min (1/32) (s*(1-s)/3)
    have m : -(1/32) ≤ d := neg_le_neg (min_le_left _ _)
    have n : -(s*(1-s)/3) ≤ d := neg_le_neg (min_le_right _ _)
    have a : d ≤ 0 := neg_nonpos.mpr (le_min (by norm_num) (by linarith))
    have b : s*(1-s)+3*d ≤ 1/8 := by
      dsimp [d]
      rcases le_total (1/32 : ℝ) (s*(1-s)/3) with j|j
      · rw [min_eq_left j]; linarith
      · rw [min_eq_right j]; linarith
    refine ⟨-(s+s^2-d)/2,(s+s^2+d)/2,?_,?_,?_,?_,?_⟩
    all_goals first | rw [abs_le] | rw [zero]
    all_goals constructor <;> linarith

theorem triple {s : ℝ} (p : 0 ≤ s) (q : s ≤ 1) :
    (∃ u v : ℝ, |u| ≤ 1 ∧ |v| ≤ 1 ∧
      rnd (8*(s+u)) = 0 ∧ rnd (8*(s+v)) = 0 ∧
      rnd (8*(2*s^2+u+v)) = 0) ↔ s*(1-s) ≤ 3/32 := by
  constructor
  · rintro ⟨u,v,_,_,a,b,c⟩
    linarith [((zero _).mp a).2, ((zero _).mp b).2, ((zero _).mp c).1]
  · intro e
    have r := mul_nonneg p (sub_nonneg.mpr q)
    let a := min (s*(1-s)) (1/16)
    have m : a ≤ s*(1-s) := min_le_left _ _
    have n : a ≤ 1/16 := min_le_right _ _
    have h : 0 ≤ a := le_min r (by norm_num)
    have u : s*(1-s)-1/32 ≤ a := le_min (by linarith) (by linarith)
    refine ⟨a-s,a-s,?_,?_,?_,?_,?_⟩
    all_goals first | rw [abs_le] | rw [zero]
    all_goals constructor <;> linarith
end Cracks33
#print axioms Cracks33.zero
#print axioms Cracks33.strip
#print axioms Cracks33.triple
