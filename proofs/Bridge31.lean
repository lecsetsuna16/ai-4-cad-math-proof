import Path31
import Mathlib.Tactic.FieldSimp

namespace Bridge31
open Even31 Path31
noncomputable section
set_option autoImplicit false

def bad (q : Bool) (w : ℝ) := if q then 5*w else 5/2
theorem ends (t w : ℝ) (ht : t ≤ 1) (hw : 4/5 ≤ w) :
    (1-t)*(5/2)+5*t*w ≤ 5*w := by
  linarith [mul_nonneg (sub_nonneg.mpr ht) (show 0 ≤ 5*w-5/2 by linarith)]

theorem false_tie : (∃ (q : Bool) (j : ℤ), j%4=1 ∧ bad q 1 = (j:ℝ)/2) ∧
    ¬ Active (bad false) (4/5) (8/5) := by
  constructor
  · exact ⟨false,5,by norm_num,by norm_num [bad]⟩
  · intro h
    have p := h 1 (3/2) (by norm_num [Band]) (by norm_num [Band]) (by norm_num)
    norm_num [bad] at p

theorem constant_pair (q : Bool) :
    coded bad 1 q = (if q then 5 else 2) ∧
    coded bad (1001/1000) q = (if q then 5 else 2) := by
  cases q <;> constructor <;> apply eval_cell <;> norm_num [bad, Cell]

theorem counterexample : ¬ Solves (coded bad) (4/5) (8/5) 1 := by
  rintro ⟨π,h⟩
  obtain ⟨_,u⟩ := h 1 (by norm_num [Band])
  obtain ⟨_,v⟩ := h (1001/1000) (by norm_num [Band])
  have k : coded bad 1 = coded bad (1001/1000) :=
    funext fun q => (constant_pair q).1.trans (constant_pair q).2.symm
  rw [k] at u
  have z := (deterministic u v).2
  norm_num [Truth] at z

def den (B x : ℝ) := 1+(x-1)*B
def point (K B x : ℝ) := K*x*B / den B x

theorem dpos {x B : ℝ} (hx : Band (4/5) (8/5) x) (b : 0 ≤ B) (c : B ≤ 1/4) :
    19/20 ≤ den B x ∧ 0 < den B x := by
  have r : 19/20 ≤ den B x := Glued30.positive_weight hx.1 b c
  exact ⟨r,by linarith⟩

theorem difference (K B x y : ℝ) (p : 0 < den B x) (q : 0 < den B y) :
    (point K B y-point K B x)*(den B x*den B y) = K*B*(1-B)*(y-x) := by
  unfold point
  field_simp
  unfold den
  ring

theorem coeff_bound {K B : ℝ} (k : 0 < K) (m : K ≤ 24)
    (c : B ≤ 1/4) : K*B*(1-B) ≤ 9/2 := by
  have l : 0 ≤ (1/4-B)*(3/4-B) := mul_nonneg (by linarith) (by linarith)
  have r : B*(1-B) ≤ 3/16 := by linarith
  linarith [mul_le_mul_of_nonneg_left r k.le]

theorem law {K B t : ℝ} (k : 0 < K) (m : K ≤ 24) (b : 0 ≤ B) (c : B ≤ 1/4)
    (ht : Band (4/5) (8/5) t) :
    (Active (point K B) (4/5) (8/5) ∧ Cont (point K B) (4/5) (8/5) t) ∨
    Flat (point K B) (4/5) (8/5) := by
  rcases b.eq_or_lt with z|z
  · right
    intro x y _ _
    simp [point,← z]
  left
  constructor
  · intro x y hx hy h
    have A := (dpos hx b c).2
    have C := (dpos hy b c).2
    have r : 0 < K*B*(1-B)*(y-x) :=
      mul_pos (mul_pos (mul_pos k z) (by linarith)) (by linarith)
    by_contra! neg
    linarith [difference K B x y A C,
      mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr neg) (mul_pos A C).le]
  · intro ε e
    refine ⟨ε/5,by linarith,?_⟩
    intro x hx l
    obtain ⟨a,p⟩ := dpos ht b c
    obtain ⟨d,q⟩ := dpos hx b c
    have ss : 361/400 ≤ den B t * den B x := by
      have g := mul_le_mul a d (by norm_num) p.le
      linarith
    have k0 : 0 < K*B*(1-B) := mul_pos (mul_pos k z) (by linarith)
    have s := difference K B t x p q
    have r := congrArg abs s
    simp only [abs_mul,abs_of_pos k,abs_of_pos z,abs_of_pos (show 0 < 1-B by linarith),
      abs_of_pos p,abs_of_pos q] at r
    by_contra! ge
    have j := mul_le_mul ge ss (by norm_num) (abs_nonneg _)
    linarith [mul_lt_mul_of_pos_left l k0,mul_le_mul_of_nonneg_right (coeff_bound k m c) e.le]

theorem two_levels {K B : ℝ} (k : 0 < K) (m : K ≤ 24) (b : 0 ≤ B) (c : B ≤ 1/4) :
    point K B 1 - point K B (49/57) ≤ 4800/6859 := by
  obtain ⟨a,p⟩ := dpos (x:=49/57) (by norm_num [Band]) b c
  obtain ⟨d,q⟩ := dpos (x:=1) (by norm_num [Band]) b c
  have ss := mul_le_mul a d (by norm_num) p.le
  by_contra! h
  have r := mul_lt_mul_of_pos_right h (mul_pos p q)
  linarith [difference K B _ _ p q,coeff_bound k m c]

theorem single_cannot_serve_both {K B : ℝ} (k : 0 < K) (m : K ≤ 24) (b : 0 ≤ B)
    (c : B ≤ 1/4) :
    ¬ (One (coded (fun _ : Unit => point K B)) (4/5) (8/5) 1 ∧
       One (coded (fun _ : Unit => point K B)) (4/5) (8/5) (49/57)) := by
  rintro ⟨one,two⟩
  have h1 := (proposition3 (f:=fun _ : Unit => point K B) (a:=4/5) (b:=8/5) (t:=1)
    (by norm_num) (by norm_num) (fun _ => law k m b c (by norm_num [Band]))).2.mpr one
  have h2 := (proposition3 (f:=fun _ : Unit => point K B) (a:=4/5) (b:=8/5) (t:=49/57)
    (by norm_num) (by norm_num) (fun _ => law k m b c (by norm_num [Band]))).2.mpr two
  obtain ⟨_,grow,j,p,hj⟩ := h1
  obtain ⟨_,_,i,q,hi⟩ := h2
  have a := grow (49/57) 1 (by norm_num [Band]) (by norm_num [Band]) (by norm_num)
  have h : (i:ℝ) < (j:ℝ) := by linarith
  have u : i < j := by exact_mod_cast h
  have v : i+4 ≤ j := by omega
  have w : (i:ℝ)+4 ≤ (j:ℝ) := by exact_mod_cast v
  linarith [two_levels k m b c]

theorem manual_high (w : ℝ) (hw : Band (4/5) (8/5) w) :
    rnd (point 24 (5/48) w) ≤ 2 ↔ w ≤ 1 := by
  rw [cut_even _ _ (by norm_num)]
  unfold point
  rw [div_le_iff₀ (dpos hw (by norm_num) (by norm_num)).2]
  unfold den
  push_cast
  constructor <;> intro h <;> linarith

theorem manual_low (w : ℝ) (hw : Band (4/5) (8/5) w) :
    rnd (point 24 (285/2392) w) ≤ 2 ↔ w ≤ 49/57 := by
  rw [cut_even _ _ (by norm_num)]
  unfold point
  rw [div_le_iff₀ (dpos hw (by norm_num) (by norm_num)).2]
  unfold den
  push_cast
  constructor <;> intro h <;> linarith

end
end Bridge31

#print axioms Bridge31.ends
#print axioms Bridge31.false_tie
#print axioms Bridge31.constant_pair
#print axioms Bridge31.counterexample
#print axioms Bridge31.dpos
#print axioms Bridge31.difference
#print axioms Bridge31.coeff_bound
#print axioms Bridge31.law
#print axioms Bridge31.two_levels
#print axioms Bridge31.single_cannot_serve_both
#print axioms Bridge31.manual_high
#print axioms Bridge31.manual_low
