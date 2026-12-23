import Even31

namespace Bridge37
open Even31
noncomputable section
set_option autoImplicit false

/-- ABC, promises and the 0.63 envelope. -/
theorem sum_sides (s n m p : ℝ) (i j k : ℤ) (rel : n+m+p=3*s)
    (a : |n-i| < 63/100) (b : |m-j| < 63/100) (c : |p-k| < 63/100) :
    (s ≤ -3/5 → i+j+k ≤ 0) ∧ (3/5 ≤ s → 0 ≤ i+j+k) := by
  obtain ⟨a1,a2⟩ := abs_lt.mp a
  obtain ⟨b1,b2⟩ := abs_lt.mp b
  obtain ⟨c1,c2⟩ := abs_lt.mp c
  constructor
  · intro e
    have h : ((i+j+k:ℤ):ℝ) < 1 := by push_cast; linarith
    have hh : i+j+k < 1 := by exact_mod_cast h
    omega
  · intro e
    have h : (-1:ℝ) < ((i+j+k:ℤ):ℝ) := by push_cast; linarith
    have hh : -1 < i+j+k := by exact_mod_cast h
    omega

theorem same_zero {i j k a b c : ℤ} (x : a ≤ i) (y : b ≤ j) (z : c ≤ k)
    (hi : i+j+k = 0) (bd : 0 ≤ a+b+c) : a=i ∧ b=j ∧ c=k := by
  omega

theorem narrow_digit {n m p : ℝ} {i j k : ℤ} (sum : n+m+p=9/5)
    (h : i+j+k=0) (x : |n-i| < 63/100)
    (y : |m-j| < 63/100) (z : |p-k| < 63/100)
    (l : -77/100 ≤ n) (u : n ≤ 197/100) :
    54/100 < n-i ∧ -1 ≤ i ∧ i ≤ 1 := by
  obtain ⟨_,x1⟩ := abs_lt.mp x
  obtain ⟨_,y1⟩ := abs_lt.mp y
  obtain ⟨_,z1⟩ := abs_lt.mp z
  have ih : (i:ℝ)+j+k=0 := by exact_mod_cast h
  have h1 : (-2:ℝ) < i := by linarith
  have h2 : (i:ℝ) < 2 := by linarith
  have g1 : -2 < i := by exact_mod_cast h1
  have g2 : i < 2 := by exact_mod_cast h2
  exact ⟨by linarith,by omega,by omega⟩

/-- At the common-drift cutoff the half bin belongs to the even nominal code. -/
theorem at_cut {w d e : ℝ} (n : ℤ) (even : n%2=0)
    (bw : |w| ≤ 1/25) (bd : |d| ≤ 41/100) (be : |e| ≤ 1/20) :
    rnd (n+w+d+e) = n := by
  obtain ⟨l,r⟩ := abs_le.mp bw
  obtain ⟨u,v⟩ := abs_le.mp bd
  obtain ⟨a,b⟩ := abs_le.mp be
  apply eval_cell
  right
  exact ⟨even,by linarith,by linarith⟩

theorem new_alias {d : ℝ} (n : ℤ) (l : 41/100 < d) (r : d ≤ 43/100) :
    rnd ((n:ℝ)+1/25+d+1/20) = n+1 ∧
    rnd ((n:ℝ)+2-1/25-d-1/20) = n+1 ∧ rnd d = 0 ∧ rnd (-d) = 0 := by
  refine ⟨?_,?_,?_,?_⟩ <;> apply eval_cell <;> left <;>
    push_cast <;> constructor <;> linarith

theorem knot_open {d : ℝ} (h : 41/100 < d) :
    ∃ b : ℝ, 41/100 < b ∧ b ≤ 43/100 ∧ b ≤ d := by
  exact ⟨min d (43/100),lt_min h (by norm_num),min_le_right _ _,min_le_left _ _⟩
end
end Bridge37
#print axioms Bridge37.sum_sides
#print axioms Bridge37.same_zero
#print axioms Bridge37.narrow_digit
#print axioms Bridge37.at_cut
#print axioms Bridge37.new_alias
#print axioms Bridge37.knot_open
