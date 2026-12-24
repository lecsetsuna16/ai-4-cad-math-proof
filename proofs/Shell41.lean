import Cover40

namespace Shell41
set_option autoImplicit false
variable {X I : Type}

/-- The mask is determined by a domain and not necessarily known to the receiver.
    Each index p stands for a pair (allowed mask, possible peak). -/
def report (mask : I → Bool) (z : I → ℝ) : I → Option ℝ :=
  fun i => if mask i then some (z i) else none

theorem needCover (a b c : ℝ) (eps : I → ℝ) (loss : X → I → ℝ)
    (mask : X → I → Bool) (code : I → ℝ → ℝ)
    (mono : ∀ i, Monotone (code i)) (he : ∀ i, 0 ≤ eps i)
    (decide : (I → Option ℝ) → Bool)
    (low : ∀ p, decide (report (mask p) (fun i => code i (a+c+eps i))) = false)
    (high : ∀ p, ∀ e : I → ℝ, (∀ i, -eps i ≤ e i ∧ e i ≤ eps i) →
       decide (report (mask p) (fun i =>
          code i (max (a+2*c) (b-loss p i) - c + e i))) = true) :
    ∀ p, ∃ i, mask p i = true ∧ code i (a+c+eps i) < code i (b-loss p i-c-eps i) := by
  classical
  intro p
  by_contra h
  let e := fun i => max (-eps i) (Cover40.noise a b c (eps i) (loss p i))
  have eq : report (mask p) (fun i => code i (a+c+eps i)) =
      report (mask p) (fun i => code i (max (a+2*c) (b-loss p i) - c + e i)) := by
    funext i
    by_cases m : mask p i = true
    · simp only [report,m,if_true]
      exact congrArg some (Cover40.hidden _ _ _ _ _ _ (mono i) (he i)
        (fun z => h ⟨i,m,z⟩))
    · simp [report,m]
  have l := low p
  rw [eq, high p e (fun i => Cover40.noiseValid _ _ _ _ _ (he i))] at l
  contradiction

theorem enough (mask : X → I → Bool) (base least : I → ℝ) (loss : X → I → ℝ)
    (code : I → ℝ → ℝ) (mono : ∀ i, Monotone (code i))
    (cover : ∀ p, ∃ i, mask p i = true ∧ base i < code i (least i-loss p i))
    (p : X) (r : I → Option ℝ)
    (seen : ∀ i, mask p i = true → ∃ x, least i-loss p i ≤ x ∧ r i = some (code i x)) :
    ∃ i z, r i = some z ∧ base i < z := by
  obtain ⟨i,u,v⟩ := cover p
  obtain ⟨x,h,g⟩ := seen i u
  exact ⟨i,_,g,lt_of_lt_of_le v (mono i h)⟩

theorem radius (l u M B c e loss z : ℝ)
    (low : z-c-e ≤ l) (high : u ≤ z+c+e+loss)
    (diam : loss+2*e ≤ B) (a : l ≤ M) (b : M ≤ u) :
    |M-(l+u)/2| ≤ c+B/2 := by
  rw [abs_le]
  constructor <;> linarith

theorem sameNumber (a c R loss e : ℝ)
    (he : 0 ≤ e) (h : R ≤ loss+2*e) :
    ∃ err, -e ≤ err ∧ err ≤ e ∧
     max (a+2*c) (a+2*c+R-loss)-c+err = a+c+e := by
  have l : a+2*c ≤ max (a+2*c) (a+2*c+R-loss) := le_max_left _ _
  have u : max (a+2*c) (a+2*c+R-loss) ≤ a+2*c+2*e :=
    max_le (by linarith) (by linarith)
  exact ⟨a+2*c+e-max (a+2*c) (a+2*c+R-loss),by linarith,by linarith,by linarith⟩

/-- At a largest, sign-adjusted cardinal quadratic coefficient, the value at
    the midpoint cannot be smaller than half that coefficient. -/
theorem midpoint (a b c v : ℝ) (l : -b ≤ a) (r : -b ≤ c)
    (h : 8*v = a+6*b+c) : b ≤ 2*v := by linarith

theorem secondDiff (a b c M : ℝ) (l : |a| ≤ 2*M)
    (m : |b| ≤ 2*M) (r : |c| ≤ 2*M) : |a-2*b+c| ≤ 8*M := by
  rw [abs_le] at l m r ⊢
  constructor <;> linarith

/-- The two sorted codes must be explained using the same translation. -/
theorem sortedCodes (a b : ℕ)
    (good : a ≤ 13 ∧ b ≤ 15) (bad : 14 ≤ a ∨ 17 ≤ b) : False := by omega

end Shell41
#print axioms Shell41.needCover
#print axioms Shell41.enough
#print axioms Shell41.radius
#print axioms Shell41.sameNumber
#print axioms Shell41.midpoint
#print axioms Shell41.secondDiff
#print axioms Shell41.sortedCodes
