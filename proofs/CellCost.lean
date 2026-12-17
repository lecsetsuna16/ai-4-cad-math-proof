import SeamCell
/-! If one unchanged cell still realizes the minimum, changing another
cell cannot change that reading. Each action can detect at most one
single-cell deletion on the maximal body. We allow real-valued replies. -/
set_option autoImplicit false
noncomputable section
open Finset
open scoped Classical
namespace CellCost
variable {I A Q : Type}

/-- Extremes must be attainable; the intervening values need not fill an interval. -/
theorem radius {X : Type} (F : X → Q → ℝ) (a b : X)
    (bounds : ∀ x q, F a q ≤ F x q ∧ F x q ≤ F b q) (eps : ℝ) :
    (∃ decoder : Q → ℝ, ∀ x q, |decoder q - F x q| ≤ eps) ↔
      ∀ q, F b q-F a q ≤ 2*eps := by
  constructor
  · rintro ⟨d,good⟩ q
    have x := abs_le.mp (good a q)
    have y := abs_le.mp (good b q)
    linarith
  · intro h
    exact ⟨fun q => (F b q + F a q)/2,fun x q =>
      abs_le.mpr ⟨by linarith [h q,bounds x q],by linarith [h q,bounds x q]⟩⟩

def scarce (base : A → ℝ) (alt : I → A → ℝ) :=
  ∀ s, ∃ i, ∀ j, j ≠ i → alt j s = base s

theorem witness (base : A → ℝ) (alt : I → A → ℝ) (cell : I → A → ℝ)
    (achieve : ∀ s, ∃ i, cell i s = base s)
    (smaller : ∀ j s, base s ≤ alt j s)
    (keep : ∀ j i s, j ≠ i → alt j s ≤ cell i s) :
    scarce base alt := by
  intro s
  obtain ⟨i,eq⟩ := achieve s
  exact ⟨i,fun j ne => le_antisymm ((keep j i s ne).trans eq.le) (smaller j s)⟩

/-- Every deterministic strategy of bounded depth, with early termination. -/
inductive Plan (A Q : Type) : ℕ → Type where
  | leaf {n : ℕ} (reply : Q → ℝ) : Plan A Q n
  | branch {n : ℕ} (action : A) (next : ℝ → Plan A Q n) : Plan A Q (n+1)

def play (obs : A → ℝ) : {n : ℕ} → Plan A Q n → (Q → ℝ)
  | _, .leaf r => r
  | _, .branch a next => play obs (next (obs a))

variable {base : A → ℝ} {alt : I → A → ℝ} {n : ℕ}

theorem transcript (limited : scarce base alt) (plan : Plan A Q n) :
    ∃ S : Finset I, S.card ≤ n ∧ ∀ j, j ∉ S → play (alt j) plan = play base plan := by
  induction plan with
  | leaf r => exact ⟨∅,by simp,fun _ _ => rfl⟩
  | @branch n a next ih =>
    obtain ⟨i,stable⟩ := limited a
    obtain ⟨S,card,rest⟩ := ih (base a)
    refine ⟨insert i S,(card_insert_le _ _).trans (Nat.succ_le_succ card),?_⟩
    intro j skip
    have z : j ≠ i ∧ j ∉ S := by simpa using skip
    rw [play,play,stable _ z.1]
    exact rest _ z.2

theorem lower [Fintype I] (limited : scarce base alt) (plan : Plan A Q n)
    (f : Q → ℝ) (g : I → Q → ℝ) {eps : ℝ}
    (far : ∀ j, ∃ q, 2*eps < |f q-g j q|)
    (good : ∀ q, |play base plan q-f q| ≤ eps)
    (others : ∀ j q, |play (alt j) plan q-g j q| ≤ eps) :
    Fintype.card I ≤ n := by
  obtain ⟨S,card,same⟩ := transcript limited plan
  have all : univ ⊆ S := by
    intro j _
    by_contra miss
    obtain ⟨q,m⟩ := far j
    have b := abs_le.mp (others j q)
    rw [same j miss] at b
    have z := abs_le.mp (good q)
    exact (not_le_of_gt m) (abs_le.mpr ⟨by linarith,by linarith⟩)
  rw [← card_univ]
  exact (card_le_card all).trans card

end CellCost
end

#print axioms CellCost.radius
#print axioms CellCost.witness
#print axioms CellCost.transcript
#print axioms CellCost.lower
