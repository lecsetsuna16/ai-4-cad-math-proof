import VisibleCode
/-! Round 11. One choice of noisy experiments, followed by any visible
query. No assumptions on cardinality of the design family or the query set. -/
noncomputable section
set_option autoImplicit false
open scoped Classical
open CutShell VisibleCode
namespace ProbeDesign
variable {X I Q : Type}

def allowed (f : I → X → ℝ) (eta : I → ℝ) (x : X) (v : I → ℝ) :=
  ∀ i, |f i x - v i| ≤ eta i

def adequate (f : I → X → ℝ) (eta : I → ℝ) (T : X → Q → ℝ) (eps : ℝ) :=
  ∃ read : (I → ℝ) → Q → ℝ, ∀ x y,
    allowed f eta x y → ∀ q, |read y q - T x q| ≤ eps

theorem overlap (f : I → X → ℝ) (eta : I → ℝ) (x z : X) :
    (∃ v, allowed f eta x v ∧ allowed f eta z v) ↔
    ∀ i, |f i x - f i z| ≤ 2*eta i := by
  constructor
  · rintro ⟨v,u,w⟩ i
    obtain ⟨l,r⟩ := abs_le.mp (u i)
    obtain ⟨a,b⟩ := abs_le.mp (w i)
    exact abs_le.mpr ⟨by linarith,by linarith⟩
  · intro h
    refine ⟨fun i => (f i x + f i z)/2,?_,?_⟩ <;>
      intro i <;> have a := abs_le.mp (h i) <;> rw [abs_le] <;>
      constructor <;> linarith

theorem criterion (f : I → X → ℝ) (eta : I → ℝ) (T : X → Q → ℝ) (eps : ℝ) :
    adequate f eta T eps ↔ ∀ x z, (∀ i, |f i x - f i z| ≤ 2*eta i) →
      ∀ q, |T x q-T z q| ≤ 2*eps := by
  constructor
  · rintro ⟨read,h⟩ x z same q
    obtain ⟨v,u,w⟩ := (overlap f eta x z).mpr same
    have a := abs_le.mp (h x v u q)
    have b := abs_le.mp (h z v w q)
    exact abs_le.mpr ⟨by linarith,by linarith⟩
  · intro h
    let obs (s : X × Q) (a : (I → ℝ) × Q) := allowed f eta s.1 a.1 ∧ s.2 = a.2
    have ok : Recovery.Achieves obs (fun s => T s.1 s.2) eps := by
      rw [Recovery.scalar_iff]
      rintro ⟨x,i⟩ ⟨z,j⟩ ⟨v,k⟩ ⟨u,a⟩ ⟨w,b⟩
      change i = k at a
      change j = k at b
      subst i
      subst j
      exact h x z ((overlap f eta x z).mp ⟨v,u,w⟩) k
    obtain ⟨read,yes⟩ := ok
    exact ⟨fun y q => read (y,q),fun x y u q => yes (x,q) (y,q) ⟨u,rfl⟩⟩

/-- A left anchor before every possible smaller centre, with strict slack.
The condition only covers starts strictly below H - r. -/
def Anchors (Z : I → ℝ) (L H h r : ℝ) :=
  ∀ a : ℝ, L ≤ a → a+r < H → ∃ i, Z i ≤ a ∧ a < Z i + h-r

theorem one_side {Z : I → ℝ} {L H h r a b : ℝ} (cover : Anchors Z L H h r)
    (lo : L ≤ a) (hi : b ≤ H)
    (close : ∀ i, |depth h a (Z i)-depth h b (Z i)| ≤ r) : b-a ≤ r := by
  by_contra! gap
  obtain ⟨i,l,u⟩ := cover a lo (by linarith)
  have t := (abs_le.mp (close i)).2
  have nn : 0 ≤ r := (abs_nonneg _).trans (close i)
  unfold depth at t
  rw [abs_of_nonpos (sub_nonpos.mpr l),
      abs_of_nonpos (show Z i - b ≤ 0 by linarith)] at t
  have first : 0 ≤ h - -(Z i - a) := by linarith
  rw [max_eq_right first] at t
  rcases le_total 0 (h - -(Z i - b)) with v|v
  · rw [max_eq_right v] at t;linarith
  · rw [max_eq_left v] at t;linarith

theorem anchored {Z : I → ℝ} {L H h r a b : ℝ} (cover : Anchors Z L H h r)
    (ha : L ≤ a ∧ a ≤ H) (hb : L ≤ b ∧ b ≤ H)
    (close : ∀ i, |depth h a (Z i)-depth h b (Z i)| ≤ r) : |a-b| ≤ r := by
  have x := one_side cover ha.1 hb.2 close
  have y := one_side cover hb.1 ha.2 (fun i => by rw [abs_sub_comm]; exact close i)
  exact abs_le.mpr ⟨by linarith,y⟩

theorem window_obstacle {Z : I → ℝ} {L H h r : ℝ} (pos : 0 < r)
    (works : ∀ a b : ℝ, L ≤ a → a ≤ H → L ≤ b → b ≤ H →
        (∀ i, |depth h a (Z i)-depth h b (Z i)| ≤ r) → |a-b| ≤ r)
    (a b : ℝ) (la : L ≤ a) (ub : b ≤ H) (gap : a+r < b) :
    ∃ i, r < |depth h a (Z i)-depth h b (Z i)| := by
  by_contra none
  have bound := works a b la (by linarith) (by linarith) ub
    (fun i => le_of_not_gt (fun high => none ⟨i,high⟩))
  linarith [(abs_le.mp bound).1]

theorem equality_flank {h r a z : ℝ} (pos : 0 < r)
    (hit : r ≤ |depth h a z-depth h (a+r) z|) :
    (z-h ≤ a ∧ a ≤ z-r) ∨ (z ≤ a ∧ a ≤ z+h-r) := by
  simp only [depth,abs_eq_max_neg,max_def] at hit
  split_ifs at hit <;> (first | (exfalso;linarith) | (left;constructor <;> linarith) | (right;constructor <;> linarith))

end ProbeDesign
end

#print axioms ProbeDesign.overlap
#print axioms ProbeDesign.criterion
#print axioms ProbeDesign.one_side
#print axioms ProbeDesign.anchored
#print axioms ProbeDesign.window_obstacle
#print axioms ProbeDesign.equality_flank
