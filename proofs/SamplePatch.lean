import Recovery

/-! Round 8. Heights in micrometres. The two physical coordinates
are 40*u mm and 20*v mm. Biquadratic Bernstein coefficients, a
uniform full-patch bound, endpoint lower bounds and probe differences. -/
set_option autoImplicit false
noncomputable section
namespace SamplePatch

def g (u : ℝ) := 4*u*(1-u)
def z (x y c d u v : ℝ) :=
  10000 + 80*(x+y*g u*(2*v-1)) + 100*v*(1-v) + 4*c*(1-g u) + 40*d*g u*g v

def bez (u a b c : ℝ) := (1-u)^2*a + 2*u*(1-u)*b + u^2*c
def row (x y c d a v : ℝ) :=
  bez v (10000+80*x-80*y*a+4*c*(1-a))
        (10000+80*x+50+4*c*(1-a)+80*d*a)
        (10000+80*x+80*y*a+4*c*(1-a))

theorem bezier (x y c d u v : ℝ) :
    z x y c d u v = bez u (row x y c d 0 v) (row x y c d 2 v)
                             (row x y c d 0 v) := by
  unfold z row bez g
  ring

theorem corners (x y c d u v : ℝ) (hu : u = 0 ∨ u = 1) (hv : v = 0 ∨ v = 1) :
    z x y c d u v = 10000 + 80*x + 4*c := by
  rcases hu with rfl|rfl <;> rcases hv with rfl|rfl <;> norm_num [z,g]

theorem shape (x y c d : ℝ) :
    z x y c d 0 (1/2) - (z x y c d 0 0 + z x y c d 0 1)/2 = 25 := by
  unfold z g
  ring

theorem arch {u : ℝ} (l : 0 ≤ u) (r : u ≤ 1) : 0 ≤ g u ∧ g u ≤ 1 := by
  unfold g
  exact ⟨mul_nonneg (by positivity) (by linarith),by nlinarith [sq_nonneg (2*u-1)]⟩

theorem longitudinal (v : ℝ) :
    80 * |2*v-1| + 40*g v ≤ 80 := by
  unfold g
  rcases le_total 0 (2*v-1) with h|h
  · rw [abs_of_nonneg h]
    nlinarith [sq_nonneg (1-v)]
  · rw [abs_of_nonpos h]
    nlinarith [sq_nonneg v]

theorem vertical_edge (x y c d y' c' d' u v : ℝ)
    (hu : 0 ≤ u ∧ u ≤ 1) (hv : 0 ≤ v ∧ v ≤ 1)
    (dy : |y-y'| ≤ 1) (dc : |c-c'| ≤ 1) (dd : |d-d'| ≤ 1) :
    |z x y c d u v - z x y' c' d' u v| ≤ 80 := by
  obtain ⟨bu,lu⟩ := arch hu.1 hu.2
  have bv := (arch hv.1 hv.2).1
  have aux : |80*(y-y')*(2*v-1)+40*(d-d')*g v| ≤ 80 := by
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_mul (80:ℝ), abs_mul (40*(d-d')),abs_mul (40:ℝ),abs_of_nonneg bv]
    norm_num
    nlinarith [longitudinal v,mul_le_mul_of_nonneg_right dy (abs_nonneg (2*v-1)),
      mul_le_mul_of_nonneg_right dd bv]
  have h : z x y c d u v - z x y' c' d' u v =
      g u*(80*(y-y')*(2*v-1)+40*(d-d')*g v)+(1-g u)*(4*(c-c')) := by
    unfold z
    ring
  rw [h]
  apply (abs_add_le _ _).trans
  rw [abs_mul,abs_of_nonneg bu,abs_mul (1-g u),abs_of_nonneg (sub_nonneg.mpr lu),
      abs_mul (4:ℝ)]
  norm_num
  nlinarith [mul_le_mul_of_nonneg_left aux bu,
    mul_le_mul_of_nonneg_left dc (sub_nonneg.mpr lu)]

theorem rail (x x' y c d u v : ℝ) :
    z x y c d u v - z x' y c d u v = 80*(x-x') := by
  unfold z
  ring

theorem ends (x y c d x' y' c' d' : ℝ) :
    max |z x y c d (1/2) 0 - z x' y' c' d' (1/2) 0|
        |z x y c d (1/2) 1 - z x' y' c' d' (1/2) 1| =
        80*(|x-x'|+|y-y'|) := by
  have e0 : z x y c d (1/2) 0 - z x' y' c' d' (1/2) 0 = 80*((x-x')-(y-y')) := by
    unfold z g
    ring
  have e1 : z x y c d (1/2) 1 - z x' y' c' d' (1/2) 1 = 80*((x-x')+(y-y')) := by
    unfold z g
    ring
  rw [e0,e1,abs_mul,abs_mul (80:ℝ)]
  norm_num
  generalize x-x' = a
  generalize y-y' = b
  simp only [abs_eq_max_neg, max_def]
  split_ifs <;> linarith

theorem probes (x y c s a : ℝ) :
    z x (y+s) c (s*a) (1/2) (1/2) - z x y c 0 (1/2) (1/2) = 40*s*a ∧
    z x (y+s) c (s*a) (1/2) (1/4) - z x y c 0 (1/2) (1/4) = s*(-40+30*a) ∧
    z x (y+s) c (s*a) (1/2) 1 - z x y c 0 (1/2) 1 = 80*s := by
  unfold z g
  constructor
  · ring
  constructor <;> ring

theorem common_readout (x y r : ℝ) :
    (∃ b, |x-b| ≤ r ∧ |y-b| ≤ r) ↔ |x-y| ≤ 2*r := by
  constructor
  · rintro ⟨b,h,k⟩
    rw [abs_le] at h k ⊢
    constructor <;> linarith
  · intro h
    rw [abs_le] at h
    refine ⟨(x+y)/2,?_⟩
    rw [abs_le,abs_le]
    constructor <;> constructor <;> linarith

end SamplePatch
end

#print axioms SamplePatch.bezier
#print axioms SamplePatch.corners
#print axioms SamplePatch.shape
#print axioms SamplePatch.arch
#print axioms SamplePatch.longitudinal
#print axioms SamplePatch.vertical_edge
#print axioms SamplePatch.rail
#print axioms SamplePatch.ends
#print axioms SamplePatch.probes
#print axioms SamplePatch.common_readout
