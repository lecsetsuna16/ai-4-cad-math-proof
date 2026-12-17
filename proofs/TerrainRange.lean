import FiveGlobal
/-! Global change of quantifiers and the pyramid-profile extremum.
The triangulation and cone computations are separate geometric steps. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 600000
open CutShell FiveTerrain FiveGlobal
namespace TerrainRange

theorem transport (B : Body) (b : ∃ p, B p) (q x : Point) :
    D B q ≤ CutShell.dist q x + D B x := by
  apply (sub_le_iff_le_add').mp
  apply far b
  intro p hp
  linarith [atBody (q:=q) hp,tri q x p]

theorem oneWay (A B : Body) (a : ∃ p, A p) (b : ∃ p, B p) (e : ℝ) :
    (∀ q, D B q - D A q ≤ e) ↔ ∀ x, A x → D B x ≤ e := by
  constructor
  · intro ok x hx
    simpa [zero hx] using ok x
  · intro hit q
    suffices D B q-e ≤ D A q by linarith
    apply far a
    intro p hp
    linarith [hit p hp,transport B b q p]

/-- The maximizing far body is allowed to depend on the point.
It may not depend on the triangle used for a closest point on that body. -/
theorem allQueries {I : Type} (K : I → Body) (ex : ∀ i, ∃ p, K i p) (e : ℝ) :
    (∀ i j q, |D (K i) q - D (K j) q| ≤ e) ↔
      ∀ x, (∃ i, K i x) → ∀ j, D (K j) x ≤ e := by
  constructor
  · rintro h x ⟨i,k⟩ j
    exact (oneWay _ _ (ex i) (ex j) e).mp
      (fun q => (abs_le.mp (h j i q)).2) x k
  · intro h i j q
    have u := (oneWay _ _ (ex i) (ex j) e).mpr (fun x p => h x ⟨i,p⟩ j) q
    have v := (oneWay _ _ (ex j) (ex i) e).mpr (fun x p => h x ⟨j,p⟩ i) q
    exact abs_le.mpr ⟨by linarith,v⟩

theorem bottleneck {I F : Type} (face : I → F → Prop)
    (cost : F → ℝ) (total : I → ℝ)
    (attains : ∀ i, ∃ f, face i f ∧ cost f = total i)
    (lower : ∀ i f, face i f → total i ≤ cost f) (d : ℝ) :
    (∃ i, d ≤ total i) ↔ (∃ i, ∀ f, face i f → d ≤ cost f) := by
  constructor
  · rintro ⟨i,h⟩
    exact ⟨i,fun f hf => h.trans (lower i f hf)⟩
  · rintro ⟨i,h⟩
    obtain ⟨f,mem,e⟩ := attains i
    exact ⟨i,e ▸ h f mem⟩

theorem profile {H m : ℝ} (hp : 0 < H) (np : 0 ≤ m) :
    IsGreatest {r : ℝ | ∃ t : ℝ, 0 ≤ t ∧ t ≤ 1 ∧ r = min (t*H) ((1-t)*m)}
      (H*m/(H+m)) := by
  have sum : 0 < H+m := by linarith
  let t := m/(H+m)
  have lo : 0 ≤ t := div_nonneg np sum.le
  have hi : t ≤ 1 := (div_le_iff₀ sum).mpr (by linarith)
  have x : t*H = H*m/(H+m) := by unfold t;ring
  have y : (1-t)*m = H*m/(H+m) := by unfold t;field_simp;ring
  constructor
  · exact ⟨t,lo,hi,by rw [x,y,min_self]⟩
  · rintro z ⟨a,_,_,rfl⟩
    rcases le_total a t with l|l
    · exact (min_le_left _ _).trans ((mul_le_mul_of_nonneg_right l hp.le).trans x.le)
    · exact (min_le_right _ _).trans
        ((mul_le_mul_of_nonneg_right (sub_le_sub_left l 1) np).trans y.le)

end TerrainRange
end

#print axioms TerrainRange.transport
#print axioms TerrainRange.oneWay
#print axioms TerrainRange.allQueries
#print axioms TerrainRange.bottleneck
#print axioms TerrainRange.profile
