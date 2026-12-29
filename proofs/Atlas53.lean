import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/- Exact scalar core. Geometric and numerical premises are discharged separately. -/
namespace Atlas53

theorem orientedDrop (a b x y e : ℝ) (hx : x ≤ y) (ha : a - x ≤ e)
    (hb : y - b ≤ e) : a-b ≤ 2*e := by
  linarith

theorem tubeArc (m h t : ℝ) (hm : 0 ≤ m) :
    m*t*(h-t)/2 ≤ m*h^2/8 := by
  nlinarith [mul_nonneg hm (sq_nonneg (2*t-h))]

theorem bridge (p q r l u c d k : ℝ) (hm : 0 < k)
    (hs : p-r ≥ k*(l+u)) (ht : r-q ≥ k*(c+d)) (eq : p=q)
    (hl : 0≤l) (hu : 0≤u) (hc : 0≤c) (hd : 0≤d) :
    l=0 ∧ u=0 ∧ c=0 ∧ d=0 := by
  have hloss : k*(l+u+c+d) ≤ 0 := by nlinarith
  have hz : l+u+c+d ≤ 0 := le_of_mul_le_mul_left (by simpa using hloss) hm
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> linarith

theorem radialStep (x y u v a b : ℝ) :
    (x*u+y*v)*(x*b-y*a)-(x*a+y*b)*(x*v-y*u)
       = (x^2+y^2)*(u*b-v*a) := by ring

theorem blendCross (a b c d x y t : ℝ) :
    ((1-t)*a+t*c)*y - ((1-t)*b+t*d)*x =
       (1-t)*(a*y-b*x)+t*(c*y-d*x) := by ring

theorem quotientBound (x t w l h : ℝ) (hw : 0<w) (hx : l*w ≤ x)
    (hy : x ≤ h*w) (he : x=t*w) : l≤t ∧ t≤h := by
  constructor
  · exact le_of_mul_le_mul_right (by linarith) hw
  · exact le_of_mul_le_mul_right (by linarith) hw

theorem forcedRow (x u a k : ℝ) (h : u ≤ a*k) (q : a*k < x)
    (r : x ≤ u) : False := by linarith

theorem twoLevel (t v r : ℝ) (h : v=t^4*r) :
    t^6*(r-3/2)+(v-3/2) =
      t^4*(1+t^2)*r-3/2*(1+t^2)*(t^4-t^2+1) := by
  rw [h]
  ring

theorem splitDistance (m w dx dy dz t r s zeta : ℝ)
    (hx : dx-m*dy=(r+s)/2-9/64)
    (hy : w*(t*dx-dz)+m*dy=(r-s)/2) :
    (1+zeta*w*t)*dx-(1-zeta)*m*dy-zeta*w*dz =
    (r+s)/2-9/64+zeta*(r-s)/2 := by
  have h : zeta*(w*(t*dx-dz)+m*dy)=zeta*((r-s)/2) := by rw [hy]
  linarith

theorem distanceTransfer (a b e f t : ℝ)
    (h : a ≤ b+e+f) (g : t+e+f<a) : t<b := by linarith

end Atlas53

#print axioms Atlas53.orientedDrop
#print axioms Atlas53.tubeArc
#print axioms Atlas53.bridge
#print axioms Atlas53.radialStep
#print axioms Atlas53.blendCross
#print axioms Atlas53.quotientBound
#print axioms Atlas53.forcedRow
#print axioms Atlas53.twoLevel
#print axioms Atlas53.splitDistance
#print axioms Atlas53.distanceTransfer
