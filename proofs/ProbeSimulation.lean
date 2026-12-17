import ShellPlan
/-! Simulation of any allowed task-probe protocol from a noise-floor design.
The shared decoder is free and the errors admit every combination. -/
set_option autoImplicit false
noncomputable section
open ProbeDesign VisibleCode
namespace ProbeSimulation
variable {X I Q Y : Type} {m : ℕ} {eta eps : ℝ}
    {f : I → X → ℝ} {err : I → ℝ} {T : X → Q → ℝ}

/-- A deterministic protocol applied to a complete virtual answer function
has to return a legal transcript at each design for which the function
is accurate. This is the only simulation hypothesis. -/
theorem simulate (A : adequate f err T eta)
    (legal : Y → X → Prop) (run : (Q → ℝ) → Y)
    (faithful : ∀ v x, (∀ q, |v q-T x q| ≤ eta) → legal (run v) x)
    (other : Code legal T m eps) :
    Code (fun y x => allowed f err x y) T m eps := by
  obtain ⟨answer,ha⟩ := A
  obtain ⟨encode,decode,h⟩ := other
  exact ⟨fun y => encode (run (answer y)), decode, fun y x good =>
    h _ x (faithful (answer y) x (ha x y good))⟩

theorem fixed {J : Type} (A : adequate f err T eta)
    (probes : J → Q) (noise : J → ℝ) (size : ∀ j, eta ≤ noise j)
    (other : Code (fun y x => allowed (fun j => fun p => T p (probes j)) noise x y) T m eps) :
    Code (fun y x => allowed f err x y) T m eps := by
  refine simulate A _ (fun v j => v (probes j)) ?_ other
  intro v x ok j
  rw [abs_sub_comm]
  exact (ok (probes j)).trans (size j)

theorem original {J : Type} (probes : J → Cmd × CutShell.Point)
    (noise : J → ℝ) (size : ∀ j, 1/100 ≤ noise j)
    (other : Code (fun y x => allowed
      (fun j => fun p => ShellPlan.truth 6 p (probes j)) noise x y) (ShellPlan.truth 6) m eps) :
    Code (fun y x => allowed (ShellPlan.read 6 42 36 left right)
        (fun _ => 1/100) x y) (ShellPlan.truth 6) m eps :=
  fixed ShellPlan.original probes noise size other

end ProbeSimulation
end

#print axioms ProbeSimulation.simulate
#print axioms ProbeSimulation.fixed
#print axioms ProbeSimulation.original
