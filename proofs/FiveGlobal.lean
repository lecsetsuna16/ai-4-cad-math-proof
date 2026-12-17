import FiveTerrain
/-! All-space (as distinct from one query) minimax radius. -/
set_option autoImplicit false
set_option maxHeartbeats 1200000
noncomputable section
open CutShell FiveTerrain
namespace FiveGlobal

theorem nested (s : ℝ) (sign : s=1 ∨ s= -1) {p : Point} (hp : cut s p) : fan p := by
  refine ⟨hp.1,?_⟩
  rcases hp.2 with a|⟨b,c,d⟩
  · exact Or.inl a
  right
  rcases sign with rfl|rfl <;> refine ⟨?_,d,?_,?_⟩ <;> linarith

theorem match_cut (s : ℝ) (sign : s=1 ∨ s= -1) {p : Point} (a : fan p) :
    ∃ q, cut s q ∧ CutShell.dist p q ≤ 4/7 := by
  have b := a.1
  obtain ⟨l,u,g,h,m⟩ := a.1
  rcases a.2 with low|⟨left,right,bot,top⟩
  · exact ⟨p,⟨b,Or.inl low⟩,by norm_num [CutShell.dist]⟩
  by_cases thin : p.z-10 ≤ 4/7
  · let q : Point := ⟨p.x,p.y,min 10 p.z⟩
    have z : cut s q := ⟨⟨l,u,g,h,le_min (by norm_num) m⟩,.inl (min_le_left _ _)⟩
    refine ⟨q,z,?_⟩
    unfold CutShell.dist
    dsimp [q]
    rw [sub_self,sub_self,zero_pow (by decide : 2 ≠ 0),zero_add,zero_add,Real.sqrt_sq_eq_abs]
    rcases le_total p.z 10 with v|v
    · rw [min_eq_right v];norm_num
    · rw [min_eq_left v,abs_of_nonneg (sub_nonneg.mpr v)];linarith
  by_cases same : p.z-10 ≤ 2*(p.x-s*p.y)
  · exact ⟨p,⟨b,Or.inr ⟨same,by rcases sign with rfl|rfl <;> linarith,right⟩⟩,
      by norm_num [CutShell.dist]⟩
  let t := (p.z-10-2*(p.x-s*p.y))/9
  have pos : 0 ≤ t := by unfold t;linarith
  have lim : t ≤ 4/21 := by unfold t;rcases sign with rfl|rfl <;> linarith
  let q : Point := ⟨p.x+2*t,p.y-2*s*t,p.z-t⟩
  have inside : cut s q := by
    refine ⟨?_,Or.inr ?_⟩
    · dsimp [baseBox,q]
      unfold t at pos lim ⊢
      rcases sign with rfl|rfl <;> refine ⟨?_,?_,?_,?_,?_⟩ <;> linarith
    · dsimp [q,t]
      rcases sign with rfl|rfl <;> refine ⟨?_,?_,?_⟩ <;> linarith
  refine ⟨q,inside,?_⟩
  unfold CutShell.dist
  rw [Real.sqrt_le_iff]
  refine ⟨by norm_num,?_⟩
  dsimp [q]
  have sq := pow_le_pow_left₀ pos lim 2
  rcases sign with rfl|rfl <;> linarith only [sq]

theorem tri (p q r : Point) : CutShell.dist p r ≤ CutShell.dist p q + CutShell.dist q r := by
  let x := p.x-q.x
  let y := p.y-q.y
  let z := p.z-q.z
  let u := q.x-r.x
  let v := q.y-r.y
  let w := q.z-r.z
  have ip : x*u+y*v+z*w ≤ CutShell.dist p q * CutShell.dist q r := by
    have sq : (x*u+y*v+z*w)^2 ≤ (CutShell.dist p q * CutShell.dist q r)^2 := by
      rw [mul_pow,distSq,distSq]
      change _ ≤ (x^2+y^2+z^2)*(u^2+v^2+w^2)
      linarith only [sq_nonneg (x*v-y*u),sq_nonneg (x*w-z*u),sq_nonneg (y*w-z*v)]
    have nn (a b : Point) : 0 ≤ CutShell.dist a b := Real.sqrt_nonneg _
    nlinarith only [sq,mul_nonneg (nn p q) (nn q r)]
  dsimp [x,y,z,u,v,w] at ip
  have sq : (CutShell.dist p r)^2 ≤ (CutShell.dist p q+CutShell.dist q r)^2 := by
    rw [add_sq,distSq,distSq,distSq]
    linarith only [ip]
  have nn (a b : Point) : 0 ≤ CutShell.dist a b := Real.sqrt_nonneg _
  nlinarith only [sq,add_nonneg (nn p q) (nn q r)]

theorem envelope (q : Point) {B : Body} (ok : record B) :
    D fan q ≤ D B q ∧ D B q ≤ D fan q+4/7 := by
  have each (s : ℝ) (h : s=1 ∨ s= -1) :
      D fan q ≤ D (cut s) q ∧ D (cut s) q ≤ D fan q+4/7 := by
    constructor
    · exact far ⟨⟨0,0,0⟩,by norm_num [cut,baseBox]⟩
        (fun _ m => atBody (nested s h m))
    · apply (sub_le_iff_le_add).mp
      apply far ⟨Q,by norm_num [fan,baseBox,Q]⟩
      intro p hp
      obtain ⟨v,hv,small⟩ := match_cut s h hp
      linarith [atBody (q:=q) hv,tri q p v]
  rcases ok with rfl|rfl|rfl
  · exact ⟨le_rfl,by linarith⟩
  · exact each _ (Or.inl rfl)
  · exact each _ (Or.inr rfl)

theorem all_space (e : ℝ) :
    (∃ decode : Point → ℝ, ∀ B, record B → ∀ q, |decode q-D B q| ≤ e) ↔ 2/7 ≤ e := by
  constructor
  · rintro ⟨f,h⟩
    have top : D fan W = 0 := zero (by norm_num [W,fan,baseBox])
    have low : 4/7 ≤ D (cut 1) W := by
      apply cut_lower _ (Or.inl rfl) <;> norm_num [W]
    have a := abs_le.mp (h fan (Or.inl rfl) W)
    have b := abs_le.mp (h (cut 1) (Or.inr (Or.inl rfl)) W)
    linarith
  · intro h
    refine ⟨fun q => D fan q+2/7,?_⟩
    intro B ok q
    obtain ⟨l,r⟩ := envelope q ok
    exact abs_le.mpr ⟨by linarith,by linarith⟩

end FiveGlobal
end

#print axioms FiveGlobal.nested
#print axioms FiveGlobal.match_cut
#print axioms FiveGlobal.tri
#print axioms FiveGlobal.envelope
#print axioms FiveGlobal.all_space
