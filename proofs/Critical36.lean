import Even31

namespace Critical36
open Even31
noncomputable section
set_option autoImplicit false

def Can (x e : ℝ) (k : ℤ) := ∃ d : ℝ, |d| ≤ e ∧ rnd (x+d) = k

theorem one {x e : ℝ} (p : 0 ≤ e) (r : x+e < 3/2) :
    Can x e 1 ↔ 1/2 < x+e := by
  constructor
  · rintro ⟨d,b,m⟩
    rw [spec] at m
    unfold Cell at m
    norm_num at m
    linarith [(abs_le.mp b).2]
  · intro m
    refine ⟨e, le_of_eq (abs_of_nonneg p),eval_cell ?_⟩
    left
    norm_num
    constructor <;> linarith

theorem zero {x e : ℝ} (p : 0 ≤ e) (l : -1/2 < x-e) :
    Can x e 0 ↔ x-e ≤ 1/2 := by
  constructor
  · rintro ⟨d,b,m⟩
    have v := (edges ((spec _ _).mp m)).2
    norm_num at v
    linarith [(abs_le.mp b).1]
  · intro m
    refine ⟨-e,by rw [abs_neg,abs_of_nonneg p],eval_cell ?_⟩
    right
    norm_num
    constructor <;> linarith

def word100 (s e z : ℝ) : Prop :=
  |z| ≤ 1/3 ∧ 1/100-e < s*z ∧ (s-3/4)*z ≤ 1/100+e ∧ s/6-z ≤ e

def word111 (s e z : ℝ) : Prop :=
  |z| ≤ 1/3 ∧ 1/100-e < s*z ∧ 1/100-e < (s-3/4)*z ∧ 0 < s/6-z+e

theorem high100 {e : ℝ} (p : 0 ≤ e) : word100 (3/5) e (1/4) := by
  refine ⟨by norm_num,?_,?_,?_⟩ <;> linarith

theorem endpoint100 {e : ℝ} :
    (∃ z, word100 (-3/5) e z) ↔ 1/260 < e := by
  constructor
  · rintro ⟨z,_,a,b,_⟩
    linarith
  · intro h
    refine ⟨-2/195,by norm_num,?_,?_,?_⟩ <;> linarith

theorem all100 {e : ℝ} :
    (∃ s z, -1 ≤ s ∧ s ≤ -3/5 ∧ word100 s e z) ↔ 3/1100 < e := by
  constructor
  · rintro ⟨s,z,l,r,_,a,b,_⟩
    by_contra! t
    have m : z < 0 := by
      by_contra! u
      nlinarith [mul_nonpos_of_nonpos_of_nonneg (show s ≤ 0 by linarith) u]
    nlinarith [mul_nonpos_of_nonneg_of_nonpos (show 0 ≤ s+1 by linarith) m.le]
  · intro t
    refine ⟨-1,-2/275,by norm_num,by norm_num,by norm_num,?_,?_,?_⟩ <;> linarith

theorem high111 {e : ℝ} :
    (∃ z, word111 (3/5) e z) ↔ 1/100 < e := by
  constructor
  · rintro ⟨z,_,a,b,_⟩
    linarith
  · intro h
    refine ⟨0,by norm_num,?_,?_,?_⟩ <;> linarith

theorem slit111 {s : ℝ} (l : -1 ≤ s) (_r : s ≤ 1) :
    (∃ z, word111 s (1/100) z) ↔ s < 0 ∨ 3/4 < s := by
  constructor
  · rintro ⟨z,_,a,b,_⟩
    by_contra! t
    rcases le_total z 0 with k|k
    · linarith [mul_nonpos_of_nonneg_of_nonpos t.1 k]
    · linarith [mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr t.2) k]
  · rintro (t|t)
    · refine ⟨-1/4,by norm_num,?_,?_,?_⟩ <;> linarith
    · refine ⟨1/9,by norm_num,?_,?_,?_⟩ <;> linarith

theorem dualsign {num den score err margin : ℝ}
    (pos : 0 < den) (sep : err < margin)
    (close : |num-den*score| ≤ err) :
    (num ≤ -margin → score < 0) ∧ (margin ≤ num → 0 < score) := by
  obtain ⟨a,b⟩ := abs_le.mp close
  constructor
  · intro u
    by_contra! v
    linarith [mul_nonneg pos.le v]
  · intro u
    by_contra! v
    linarith [mul_nonpos_of_nonneg_of_nonpos pos.le v]
end
end Critical36
#print axioms Critical36.one
#print axioms Critical36.zero
#print axioms Critical36.high100
#print axioms Critical36.endpoint100
#print axioms Critical36.all100
#print axioms Critical36.high111
#print axioms Critical36.slit111
#print axioms Critical36.dualsign
