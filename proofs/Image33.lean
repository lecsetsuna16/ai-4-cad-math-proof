import Group33
import Even31
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.MetricSpace.Pseudo.Lemmas

namespace Image33
open Group33 Select33 Even31
set_option autoImplicit false
noncomputable section
variable {I J : Type}

/-- No closure is taken at odd half-integer boundaries. -/
theorem exact_band {l h : ℝ} (ord : l ≤ h) (k : ℤ) :
    (∃ x, l ≤ x ∧ x ≤ h ∧ rnd x = k) ↔ rnd l ≤ k ∧ k ≤ rnd h := by
  constructor
  · rintro ⟨x,a,b,rfl⟩
    exact ⟨mono a,mono b⟩
  · rintro ⟨a,b⟩
    have e : Cell (k:ℝ) k := by left; constructor <;> linarith
    rcases a.eq_or_lt with a|a
    · exact ⟨l,le_rfl,ord,a⟩
    rcases b.eq_or_lt with b|b
    · exact ⟨h,ord,le_rfl,b.symm⟩
    exact ⟨k,(ordered (in_cell l) e a).le,(ordered e (in_cell h) b).le,eval_cell e⟩

def encode (F : I → U → (J → U) → ℝ) := fun i s t => rnd (F i s t)

/-- In fact continuity of the upper raw bound along segments suffices. -/
theorem continuous_band (l h : I → U → (J → U) → ℝ)
    (ord : ∀ i s x, l i s x ≤ h i s x)
    (cont : ∀ i s a b, Continuous (fun r : U => h i s (along a b r))) :
    NoSkip (encode l) (encode h) := by
  intro i s a b k lb ha
  have za : along a b zero = a := funext fun j => (ends (a j) (b j)).1
  have ob : along a b one = b := funext fun j => (ends (a j) (b j)).2
  unfold encode at *
  by_cases c : k ≤ rnd (h i s b)
  · exact ⟨one,by rw [ob]; exact ⟨lb,c⟩⟩
  rcases ha.eq_or_lt with e|e
  · exact ⟨zero,by rw [za]; exact ⟨(mono (ord _ _ _)).trans e.ge,e.le⟩⟩
  have kk : Cell (k:ℝ) k := by left; constructor <;> linarith
  have lo : h i s b < k := ordered (in_cell _) kk (lt_of_not_ge c)
  have hi : (k:ℝ) < h i s a := ordered kk (in_cell _) e
  have ht : (k:ℝ) ∈ Set.Icc (h i s (along a b one)) (h i s (along a b zero)) := by
    rw [ob,za]; exact ⟨lo.le,hi.le⟩
  have hz : zero ≤ one := zero_le_one (α := ℝ)
  obtain ⟨r,_,p⟩ := intermediate_value_Icc' hz (cont i s a b).continuousOn ht
  have u : rnd (h i s (along a b r)) = k := (congrArg rnd p).trans (eval_cell kk)
  exact ⟨r,(mono (ord i s _)).trans u.le,u.ge⟩
end
end Image33
#print axioms Image33.exact_band
#print axioms Image33.continuous_band
