import ShellPlan
/-! Every distance query is dominated, pairwise, by a tent at the
same height. A tent cannot resolve every translate of a long step
when the sweep is too wide. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 1000000
open CutShell
namespace Sweep
variable {h c d r t L H : ℝ}

theorem slide_height (p q w : Point) (x : w.x = q.x) (y : w.y = q.y)
    (nr : 0 ≤ r) (dz : |p.z-w.z| ≤ |p.z-q.z|+r) :
    dist p w ≤ dist p q + r := by
  have zz := (coord p q).2
  have sq : (p.z-w.z)^2 ≤ (|p.z-q.z|+r)^2 := by
    rw [← sq_abs];exact pow_le_pow_left₀ (abs_nonneg _) dz _
  have eq : dist p q ^ 2 = (p.x-q.x)^2+(p.y-q.y)^2+(p.z-q.z)^2 :=
    Real.sq_sqrt (by positivity)
  unfold CutShell.dist at zz eq ⊢
  rw [Real.sqrt_le_iff,x,y]
  refine ⟨by positivity,?_⟩
  nlinarith [sq_abs (p.z-q.z),mul_le_mul_of_nonneg_right zz nr]

theorem directed (p : Point) (ok : valid h d) (nr : 0 ≤ r)
    (gain : depth h d p.z - depth h c p.z ≤ r) :
    near h d p - r ≤ near h c p := by
  apply le_csInf (actual p)
  rintro v ⟨q,⟨b,bk|edge⟩,rfl⟩
  · exact (sub_le_self _ nr).trans (near_le ⟨b,.inl bk⟩)
  obtain ⟨ri,ro,l,u⟩ := b
  have make (w : Point) (mat : material h d w) (x : w.x = q.x) (y : w.y = q.y)
      (z : |p.z-w.z| ≤ |p.z-q.z|+r) : near h d p - r ≤ dist p q := by
    linarith [near_le (p:=p) mat,slide_height p q w x y nr z]
  by_cases lo : 0 ≤ p.z
  · by_cases hi : p.z ≤ 80
    · obtain ⟨w,mat,x,y,dz⟩ := move ok ⟨q.x,q.y,p.z⟩ ⟨ri,ro,lo,hi⟩
      apply make w mat x y
      change |p.z-w.z| ≤ depth h d p.z at dz
      have e : depth h c p.z ≤ |p.z-q.z| := by
        have a := abs_sub_le q.z p.z c
        rw [abs_sub_comm q.z p.z] at a
        exact max_le (abs_nonneg _) (by linarith)
      linarith
    · apply make ⟨q.x,q.y,80⟩ ⟨⟨ri,ro,by norm_num,le_rfl⟩,.inr ?_⟩ rfl rfl
      · change |p.z-80| ≤ _
        rw [abs_of_nonneg (show 0 ≤ p.z-80 by linarith)]
        linarith [le_abs_self (p.z-q.z)]
      · change h ≤ |80-d|
        linarith [le_abs_self (80-d),ok.2.2.2]
  · apply make ⟨q.x,q.y,0⟩ ⟨⟨ri,ro,le_rfl,by norm_num⟩,.inr ?_⟩ rfl rfl
    · change |p.z-0| ≤ _
      rw [abs_of_nonpos (show p.z-0 ≤ 0 by linarith)]
      linarith [neg_le_abs (p.z-q.z)]
    · change h ≤ |0-d|
      linarith [neg_le_abs (0-d),ok.2.2.1]

theorem dominance (p : Point) (a : valid h c) (b : valid h d) :
    |near h c p-near h d p| ≤ |depth h c p.z-depth h d p.z| := by
  have l := directed (c:=d) p a (abs_nonneg _) (le_abs_self _)
  have u := directed (c:=c) (r:=|depth h c p.z-depth h d p.z|) p b (abs_nonneg _)
    (by linarith [neg_le_abs (depth h c p.z-depth h d p.z)])
  rw [abs_le]
  constructor <;> linarith

theorem symmetric {a b z : ℝ} (nr : 0 ≤ r) (sym : |2*z-a-b| ≤ r) :
    |depth h a z-depth h b z| ≤ r := by
  have h1 : |z-a| ≤ r+|z-b| := by
    apply abs_le.mpr
    obtain ⟨l,u⟩ := abs_le.mp sym
    constructor <;> linarith [neg_le_abs (z-b),le_abs_self (z-b)]
  have h2 : |z-b| ≤ r+|z-a| := by
    apply abs_le.mpr
    obtain ⟨l,u⟩ := abs_le.mp sym
    constructor <;> linarith [neg_le_abs (z-a),le_abs_self (z-a)]
  unfold depth
  rw [abs_le]
  simp only [max_def]
  split_ifs <;> constructor <;> linarith

theorem collision (z : ℝ) (nr : 0 ≤ r) (rt : r ≤ t)
    (room : t ≤ H-L) (wide : h+3/2*(t-r) ≤ H-L) :
    ∃ a, L ≤ a ∧ a+t ≤ H ∧ |depth h a z-depth h (a+t) z| ≤ r := by
  have low (a b : ℝ) (u : h-r ≤ |z-a|) (v : h-r ≤ |z-b|) :
      |depth h a z-depth h b z| ≤ r := by
    have both (p : ℝ) (q : h-r ≤ |z-p|) : 0 ≤ depth h p z ∧ depth h p z ≤ r :=
      ⟨le_max_left _ _,max_le nr (by linarith)⟩
    exact abs_le.mpr ⟨by linarith [both a u,both b v],by linarith [both a u,both b v]⟩
  by_cases l : z ≤ L+(t-r)/2
  · exact ⟨H-t,by linarith,by linarith,low _ _
      (by linarith [neg_le_abs (z-(H-t))]) (by linarith [neg_le_abs (z-(H-t+t))])⟩
  by_cases u : H-(t-r)/2 ≤ z
  · exact ⟨L,le_rfl,by linarith,low _ _
      (by linarith [le_abs_self (z-L)]) (by linarith [le_abs_self (z-(L+t))])⟩
  by_cases a : z-t/2 ≤ L
  · exact ⟨L,le_rfl,by linarith,symmetric nr (abs_le.mpr ⟨by linarith,by linarith⟩)⟩
  by_cases b : H ≤ z+t/2
  · exact ⟨H-t,by linarith,by linarith,symmetric nr (abs_le.mpr ⟨by linarith,by linarith⟩)⟩
  exact ⟨z-t/2,by linarith,by linarith,symmetric nr (abs_le.mpr ⟨by linarith,by linarith⟩)⟩

end Sweep
end

#print axioms Sweep.slide_height
#print axioms Sweep.directed
#print axioms Sweep.dominance
#print axioms Sweep.symmetric
#print axioms Sweep.collision
