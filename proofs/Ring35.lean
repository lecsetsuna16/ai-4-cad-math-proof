import Gap34

namespace Ring35
open Even31
set_option autoImplicit false

theorem sharp {s : ℝ} (p : 0 ≤ s) (q : s ≤ 1) :
    (∃ u v w : ℝ, |u| ≤ 1 ∧ |v| ≤ 1 ∧ |w| ≤ 1 ∧
      |u-v| ≤ 1/32 ∧ |v-w| ≤ 1/32 ∧ |w-u| ≤ 1/32 ∧ |u+v-2*w| ≤ 3/64 ∧
      rnd (8*(s+u)) = 0 ∧ rnd (8*(s^2+v)) = 0 ∧ rnd (8*(s+w)) = 0 ∧
      rnd ((s-u-v-w-2)/6) = 0) ↔ s*(1-s) ≤ 5/32 := by
  constructor
  · rintro ⟨u,v,w,_,_,_,m,_,_,_,a,b,_,_⟩
    linarith [(abs_le.mp m).1, ((Gap34.zero _).mp a).2, ((Gap34.zero _).mp b).1]
  · intro e
    obtain ⟨u,v,b,c,d,h,_,k⟩ := (Gap34.sharp p q).mpr e
    have j : |v-u| ≤ 1/32 := by simpa only [abs_sub_comm v u] using d
    have t := (Gap34.zero _).mp h
    have z := (Gap34.zero _).mp k
    have a : 0 ≤ s^2 := sq_nonneg _
    refine ⟨u,v,u,b,c,b,d,j,by norm_num,?_,h,k,h,?_⟩
    · rw [abs_le]
      obtain ⟨l,r⟩ := abs_le.mp j
      constructor <;> linarith
    · rw [spec]
      right
      norm_num
      obtain ⟨l,r⟩ := abs_le.mp b
      obtain ⟨m,n⟩ := abs_le.mp c
      constructor <;> linarith

theorem puncture {s u v w d : ℝ} (band : |u-2*v+w| ≤ d)
    (lo : 2+s+u-v < 31/20) (hi : 49/20 < 2+s+s^2/4+v-w) :
    9/10 - d < s^2/4 := by
  linarith [(abs_le.mp band).1]

theorem keep_strict {r t c : ℝ} (tr : t ≤ r) (bad : ¬(t < c)) :
    ¬(r < c) := fun h => bad (lt_of_le_of_lt tr h)

theorem gap_origin {d s : ℝ} (hd : d ≤ 9/10)
    (k : 9/10-d < s^2/4) : s ≠ 0 := by
  intro e
  rw [e] at k
  linarith

end Ring35
#print axioms Ring35.sharp
#print axioms Ring35.puncture
#print axioms Ring35.keep_strict
#print axioms Ring35.gap_origin
