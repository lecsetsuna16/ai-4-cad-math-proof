import Even31
namespace Gap34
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


theorem middle {x : ℝ} (a : -2 ≤ x) (b : x ≤ 2) : rnd (x/4) = 0 := by
  rw [spec]
  right
  norm_num
  constructor <;> linarith

theorem sharp {s : ℝ} (p : 0 ≤ s) (q : s ≤ 1) :
    (∃ u v : ℝ, |u| ≤ 1 ∧ |v| ≤ 1 ∧ |u-v| ≤ 1/32 ∧
      rnd (8*(s+u)) = 0 ∧ rnd ((s-u-v-3/2)/4) = 0 ∧ rnd (8*(s^2+v)) = 0) ↔
    s*(1-s) ≤ 5/32 := by
  constructor
  · rintro ⟨u,v,_,_,m,a,_,b⟩
    linarith [(abs_le.mp m).1, ((zero _).mp a).2, ((zero _).mp b).1]
  · intro e
    have r := mul_nonneg p (sub_nonneg.mpr q)
    have w : 0 ≤ s^2 := sq_nonneg _
    let d : ℝ := max 0 ((s*(1-s)-1/32)/2)
    have a : 0 ≤ d := le_max_left _ _
    have b : (s*(1-s)-1/32)/2 ≤ d := le_max_right _ _
    have c : d ≤ 1/16 := max_le (by norm_num) (by linarith)
    have f : d ≤ s*(1-s)/2 := max_le (by linarith) (by linarith)
    refine ⟨-s+d,-s^2-d,?_,?_,?_,?_,?_,?_⟩
    · rw [abs_le]; constructor <;> linarith
    · rw [abs_le]; constructor <;> linarith
    · rw [abs_le]; constructor <;> linarith
    · rw [zero]; constructor <;> linarith
    · apply middle <;> linarith
    · rw [zero]; constructor <;> linarith
end Gap34
#print axioms Gap34.zero
#print axioms Gap34.middle
#print axioms Gap34.sharp
