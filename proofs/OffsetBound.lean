import CutShell
/-! Algebraic certificates for a one-dimensional threshold calculation.
The reduction of material offset containment to these inequalities is by hand. -/
set_option autoImplicit false
set_option maxHeartbeats 1200000
noncomputable section
namespace OffsetBound

def trial (a b x y z : ℝ) := a*x+b*y+z+(x^2+y^2)/100

/-- Upper bound on every trial on the sphere from a rational witness.
Here w is the reciprocal of the vertical component of that witness. -/
theorem support (a b x y z X Y Z w : ℝ)
    (sphere : x^2+y^2+z^2=X^2+Y^2+Z^2)
    (inv : w*Z=1) (big : 10 ≤ w) :
    trial a b x y z ≤ trial a b X Y Z +
      ((a+(1/50-w)*X)^2+(b+(1/50-w)*Y)^2)/(2*(499/50)) := by
  let dx := x-X
  let dy := y-Y
  let e := a+(1/50-w)*X
  let f := b+(1/50-w)*Y
  have id : trial a b x y z-trial a b X Y Z =
      e*dx+f*dy-(w-1/50)/2*(dx^2+dy^2)-w/2*(z-Z)^2 := by
    unfold trial
    dsimp [e,f,dx,dy]
    have u := congrArg (fun r : ℝ => w*r/2) sphere
    have v := congrArg (fun r : ℝ => r*(z-Z)) inv
    dsimp at u v
    linarith only [u,v]
  have k := mul_nonneg (sub_nonneg.mpr big) (add_nonneg (sq_nonneg dx) (sq_nonneg dy))
  have l := mul_nonneg (show 0 ≤ w by linarith) (sq_nonneg (z-Z))
  change trial a b x y z ≤ trial a b X Y Z + (e^2+f^2)/(2*(499/50))
  rw [show (e^2+f^2)/(2*(499/50)) = 25/499*(e^2+f^2) by ring]
  linarith only [id,k,l,sq_nonneg (e-499/50*dx),sq_nonneg (f-499/50*dy)]

def side (g b x y u v z : ℝ) :=
  b*(x+y)+(x^2+y^2)/50+trial (g+b+x/50) (b+y/50) u v z

theorem linearCost {x t u : ℝ} (ht : |t| ≤ 1/10) (hu : |u| ≤ 1/10) :
    -(3/10)*|x-t| ≤ (x^2-t^2)+u*(x-t) := by
  have bound : |2*t+u| ≤ 3/10 := by
    obtain ⟨a,b⟩ := abs_le.mp ht
    obtain ⟨c,d⟩ := abs_le.mp hu
    exact abs_le.mpr ⟨by linarith,by linarith⟩
  have k := mul_le_mul_of_nonneg_right bound (abs_nonneg (x-t))
  rw [← abs_mul] at k
  linarith only [(abs_le.mp k).1,sq_nonneg (x-t)]

/-- For any horizontal point, one of the two terms can only increase
relative to the same trial evaluated on the diagonal. -/
theorem diagonal (g b x y u v z t : ℝ) (ht : |t| ≤ 1/10)
    (hu : |u| ≤ 1/10) (hv : |v| ≤ 1/10)
    (sign : b*(x+y-2*t)=2/25*|x+y-2*t|) :
    side g b t t u v z ≤ 2/25*|x-y|+side g b x y u v z := by
  have tri : |x-t|+|y-t| ≤ |x-y|+|x+y-2*t| := by
    simp only [abs_eq_max_neg,max_def]
    split_ifs <;> linarith
  have a := linearCost (x:=x) ht hu
  have c := linearCost (x:=y) ht hv
  unfold side trial
  linarith only [sign,tri,a,c,abs_nonneg (x-t),abs_nonneg (y-t)]

end OffsetBound
end

#print axioms OffsetBound.support
#print axioms OffsetBound.linearCost
#print axioms OffsetBound.diagonal
