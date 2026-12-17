import WindowTable

/-! A finite certificate lower bound for arbitrary cell hulls and arbitrary
shared scalar codes. Positions are translated to the feasible range starting
at 0. b i is the last window start in the hull (its supremum), not the
largest physical parameter. b and l are allowed to overlap. -/
set_option autoImplicit false
noncomputable section
open WindowTable
namespace CriticalTable
variable {n : ℕ} {h s A sigma delta E : ℝ}
variable {l b c : ℕ → ℝ}

/-- No equal lengths or equally spaced readout starts are assumed.
K starts at zero and is a monotone list. All scalar requirements of one
row are covered by that same list. At the critical budget, all right
endpoints are forced and no smaller output width is attainable. -/
theorem sharp (size : 2 ≤ n) (hp : 0 < h) (hs : h ≤ s)
    (ap : 0 ≤ A) (sig : 0 ≤ sigma)
    (scale : (n:ℝ)*s = A+sigma+((n:ℝ)-1)*h)
    (zero : c 0 = 0) (mono : Monotone c)
    (beginning : l 0 = 0) (bounds : ∀ i, i < n → 0 ≤ l i ∧ l i ≤ b i)
    (touch : ∀ i, i+1 < n → l (i+1) ≤ b i)
    (last : b (n-1) = sigma+n*h)
    (rows : ∀ i, i < n → ∀ x : ℝ, 0 ≤ x → x ≤ A+l i →
       ∃ k : Fin n, c k ≤ x ∧ x+(b i-l i+delta) ≤ c k+E)
    (cheap : E ≤ h+delta+s) :
    E = h+delta+s ∧ ∀ i, i < n → b i = sigma+((i:ℝ)+1)*h := by
  let D := fun j : ℕ => (j:ℝ)*s-c j
  let R := fun i : ℕ => if i = 0 then 0 else b (i-1)-sigma
  have sp : 0 < s := hp.trans_le hs
  have d0 : D 0 = 0 := by simp [D,zero]
  have r0 : R 0 = 0 := by simp [R]
  have rn : R n = (n:ℝ)*h := by
    have nn : n ≠ 0 := by omega
    simp [R,nn,last]
  have rs (i : ℕ) : R (i+1) = b i-sigma := by simp [R]
  have lastIn : n-1 < n := by omega
  have m : ((n-1:ℕ):ℝ) = (n:ℝ)-1 := by rw [Nat.cast_sub (by omega),Nat.cast_one]
  have dn : D (n-1) ≤ 0 := by
    have ll := (bounds _ lastIn).1
    obtain ⟨k,_,right⟩ := rows _ lastIn (A+l (n-1)) (by linarith) le_rfl
    have km : c k ≤ c (n-1) := mono (by omega)
    unfold D
    rw [m]
    linarith
  have drop (i j : ℕ) (hi : i < n)
      (need : c j + (h+delta+s) < A+b i+delta) :
      b i-l i+delta ≤ h+delta+s - (c (j+1)-c j) := by
    have low := (bounds _ hi).1
    have base : 0 ≤ c j := by rw [← zero]; exact mono (Nat.zero_le j)
    apply gap (c j) (c (j+1)) _ _ (A+l i) base (by linarith)
    · intro x left right
      obtain ⟨k,u,v⟩ := rows _ hi _ left right
      exact ⟨c k,(le_or_gt k.val j).imp (fun a => mono a) (fun a => mono a),u,by linarith⟩
    · linarith
  have law : WindowLaw n h R D := by
    intro i j hi hj test
    have gain : R (i+1)-R i ≤ b i-l i := by
      rw [rs]
      cases i with
      | zero => rw [r0,beginning]; linarith
      | succ i => rw [rs];linarith [touch i hi]
    have idx : (j:ℝ)+1 ≤ n := by exact_mod_cast (show j+1 ≤ n by omega)
    have t := shift (h+delta+s) (h+delta) h s (A+sigma) delta n j (c j) (c (j+1))
      (b i-l i) (R (i+1)) (R (i+1)-R i) rfl rfl hs scale idx gain
      (fun req => drop i j hi (by rw [rs] at req;linarith)) test
    unfold D
    rw [Nat.cast_succ]
    exact t
  have fixed := rigidity law size hp r0 rn d0 dn
  have rightEdge (i : ℕ) (hi : i < n) : b i = sigma+((i:ℝ)+1)*h := by
    have x := fixed (i+1) hi
    rw [rs,Nat.cast_succ] at x
    linarith
  have one := first_gap law size hp r0 rn d0 dn
  have front : s ≤ c 1 := by simpa [D,sub_nonpos] using one
  have two : (2:ℝ) ≤ n := by exact_mod_cast size
  have need : c 0+(h+delta+s) < A+b (n-1)+delta := by
    nlinarith [mul_le_mul_of_nonneg_right two sp.le]
  have cut := drop _ _ lastIn need
  have cap : l (n-1) ≤ sigma+((n:ℝ)-1)*h := by
    have t : n-2+1 = n-1 := by omega
    have bnd := touch (n-2) (by omega)
    rw [t] at bnd
    have z := rightEdge (n-2) (by omega)
    have e : ((n-2:ℕ):ℝ) = (n:ℝ)-2 := by rw [Nat.cast_sub size];norm_num
    rw [e] at z
    linarith
  have span : b (n-1)-l (n-1) = h := by linarith
  have w : A+l (n-1) = n*s := by linarith
  have bound := final_width s (h+delta) E sp.le (fun k : Fin n => c k) (by
    intro x left right
    obtain ⟨k,v,r⟩ := rows _ lastIn x left (right.trans w.ge)
    exact ⟨k,v,by rw [span] at r;exact r⟩)
  exact ⟨le_antisymm cheap bound,rightEdge⟩

end CriticalTable
end

#print axioms CriticalTable.sharp
