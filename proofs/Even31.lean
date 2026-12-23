import Mathlib.Data.Real.Archimedean
import Mathlib.Algebra.Order.Floor.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace Even31
set_option autoImplicit false
noncomputable section

/-- Round to nearest integer, with ties to the even endpoint. -/
def rnd (x : ℝ) : ℤ :=
  let n := ⌊x+1/2⌋
  if x+1/2 = (n:ℝ) ∧ n % 2 ≠ 0 then n-1 else n

def Cell (x : ℝ) (n : ℤ) : Prop :=
  ((n:ℝ)-1/2 < x ∧ x < n+1/2) ∨
  (n % 2 = 0 ∧ (n:ℝ)-1/2 ≤ x ∧ x ≤ n+1/2)

theorem in_cell (x : ℝ) : Cell x (rnd x) := by
  let n := ⌊x+1/2⌋
  have l : (n:ℝ) ≤ x+1/2 := Int.floor_le _
  have r : x+1/2 < (n:ℝ)+1 := Int.lt_floor_add_one _
  change Cell x (if x+1/2=(n:ℝ) ∧ n%2 ≠ 0 then n-1 else n)
  split
  next h =>
    obtain ⟨eq,odd⟩ := h
    right
    refine ⟨by omega, ?_, ?_⟩ <;> push_cast <;> linarith
  next h =>
    by_cases eq : x+1/2 = (n:ℝ)
    · right
      exact ⟨Classical.byContradiction fun odd => h ⟨eq,odd⟩, by linarith, by linarith⟩
    · left
      exact ⟨by linarith [lt_of_le_of_ne l (Ne.symm eq)], by linarith⟩

theorem edges {x : ℝ} {n : ℤ} (h : Cell x n) :
    (n:ℝ)-1/2 ≤ x ∧ x ≤ n+1/2 := by
  rcases h with h|h
  · exact ⟨h.1.le,h.2.le⟩
  · exact h.2

theorem ordered {x y : ℝ} {n m : ℤ} (hx : Cell x n) (hy : Cell y m)
    (h : n < m) : x < y := by
  have step : n+1 ≤ m := by omega
  have step' : (n:ℝ)+1 ≤ m := by exact_mod_cast step
  rcases hx with ⟨_,r⟩|⟨p,_,r⟩ <;> rcases hy with ⟨l,_⟩|⟨q,l,_⟩
  · linarith
  · linarith
  · linarith
  · have two : n+2 ≤ m := by omega
    have two' : (n:ℝ)+2 ≤ m := by exact_mod_cast two
    linarith

theorem eval_cell {x : ℝ} {n : ℤ} (h : Cell x n) : rnd x = n := by
  rcases lt_trichotomy (rnd x) n with q|q|q
  · exact (lt_irrefl _ (ordered (in_cell x) h q)).elim
  · exact q
  · exact (lt_irrefl _ (ordered h (in_cell x) q)).elim

theorem spec (x : ℝ) (n : ℤ) : rnd x = n ↔ Cell x n :=
  ⟨fun h => h ▸ in_cell x,eval_cell⟩

theorem mono {x y : ℝ} (h : x ≤ y) : rnd x ≤ rnd y := by
  by_contra! r
  exact (not_lt.mpr h) (ordered (in_cell y) (in_cell x) r)

theorem half (n : ℤ) :
    rnd ((n:ℝ)+1/2) = if n%2=0 then n else n+1 := by
  split
  next e => exact eval_cell (Or.inr ⟨e, by linarith, le_rfl⟩)
  next e =>
    apply eval_cell
    right
    refine ⟨by omega,?_,?_⟩ <;> push_cast <;> linarith

theorem cut_even (x : ℝ) (n : ℤ) (p : n%2=0) :
    rnd x ≤ n ↔ x ≤ (n:ℝ)+1/2 := by
  constructor
  · intro e
    have l : (rnd x:ℝ) ≤ n := by exact_mod_cast e
    linarith [(edges (in_cell x)).2]
  · intro e
    exact (mono e).trans (by rw [half, if_pos p])

theorem cut_odd (x : ℝ) (n : ℤ) (p : n%2≠0) :
    rnd x ≤ n ↔ x < (n:ℝ)+1/2 := by
  constructor
  · intro e
    by_contra! neg
    have h := mono neg
    rw [half, if_neg p] at h
    omega
  · intro e
    by_contra! neg
    have h : n+1 ≤ rnd x := by omega
    have l : (n:ℝ)+1 ≤ rnd x := by exact_mod_cast h
    linarith [(edges (in_cell x)).1]

def LowTie (x : ℝ) := ∃ n : ℤ, n%2=0 ∧ x=(n:ℝ)+1/2

theorem residue (x : ℝ) :
    LowTie x ↔ ∃ j : ℤ, j%4=1 ∧ x=(j:ℝ)/2 := by
  constructor
  · rintro ⟨n,h,rfl⟩
    refine ⟨2*n+1,by omega,?_⟩
    push_cast
    ring
  · rintro ⟨j,h,rfl⟩
    refine ⟨j/2,by omega,?_⟩
    have jh : j=2*(j/2)+1 := by omega
    have z : (j:ℝ)=2*((j/2:ℤ):ℝ)+1 := by exact_mod_cast jh
    linarith

theorem no_right_edge {x : ℝ} (no : ¬ LowTie x) : x < (rnd x:ℝ)+1/2 := by
  rcases in_cell x with h|h
  · exact h.2
  · exact lt_of_le_of_ne h.2.2 (fun e => no ⟨_,h.1,e⟩)

theorem edge_jump {x y : ℝ} (tie : LowTie x) (h : x < y) : rnd x < rnd y := by
  obtain ⟨n,ev,rfl⟩ := tie
  rw [half,if_pos ev]
  exact lt_of_not_ge (fun e => not_lt.mpr ((cut_even _ n ev).mp e) h)

end
end Even31

#print axioms Even31.in_cell
#print axioms Even31.edges
#print axioms Even31.ordered
#print axioms Even31.eval_cell
#print axioms Even31.spec
#print axioms Even31.mono
#print axioms Even31.half
#print axioms Even31.cut_even
#print axioms Even31.cut_odd
#print axioms Even31.residue
#print axioms Even31.no_right_edge
#print axioms Even31.edge_jump
