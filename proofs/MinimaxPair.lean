import Sweep
/-! No pair of fixed commands and 3-D distance probes can do better
than the automatically found narrower plan. Lengths in mm. -/
noncomputable section
set_option autoImplicit false
set_option maxHeartbeats 1200000
open CutShell VisibleCode ShellPlan ProbeDesign
namespace MinimaxPair
abbrev loss : ℝ := 16/425
abbrev noise2 : ℝ := 1/50
abbrev half : ℝ := 13/4
abbrev cap : ℝ := 17/32

def close (x y : X) (u : Cmd) (p : Point) :=
  |truth half x (u,p)-truth half y (u,p)| ≤ noise2

def witness (s t : Cmd) (p q : Point) :=
  ∃ x y : X, d1 x.val y.val = loss ∧ close x y s p ∧ close x y t q

theorem small (x y : X) (s : Cmd) (p : Point)
    (h : |center x.val s-center y.val s| ≤ noise2) : close x y s p :=
  (at_fixed_command (valid_all x (h:=half) (by norm_num [half]) s)
    (valid_all y (h:=half) (by norm_num [half]) s)).mpr
      ((min_le_right _ _).trans h) p

theorem direct (s t : Cmd) (p q : Point) (a b : ℝ)
    (d : |a|+|b| = loss)
    (fs : |a+b*s.val| ≤ noise2) (ft : |a+b*t.val| ≤ noise2) :
    witness s t p q := by
  have ha := abs_le.mp (show |a| ≤ loss by linarith [abs_nonneg b])
  have hb := abs_le.mp (show |b| ≤ loss by linarith [abs_nonneg a])
  let x : X := ⟨(40,0),by norm_num⟩
  let y : X := ⟨(40+a,b),by
    unfold loss at ha hb
    dsimp
    exact ⟨by linarith,by linarith,abs_le.mpr ⟨by linarith,by linarith⟩⟩⟩
  have step (u : Cmd) (z : Point) (k : |a+b*u.val| ≤ noise2) : close x y u z := by
    apply small
    rw [show center x.val u - center y.val u = -(a+b*u.val) by
      dsimp [center,x,y]; ring, abs_neg]
    exact k
  refine ⟨x,y,?_,step s p fs,step t q ft⟩
  dsimp [d1,x,y]
  rw [show (40:ℝ)-(40+a) = -a by ring,zero_sub,abs_neg,abs_neg]
  exact d

theorem start {s A B c : ℝ} (sp : 0 < s) (ap : 0 ≤ A) (bp : 0 ≤ B)
    (size : A+B=loss)
    (l : 194/5-4/5*s ≤ c) (h : c+(A+s*B) ≤ 206/5+4/5*s) :
    ∃ a b : ℝ, 194/5 ≤ a ∧ a+A ≤ 206/5 ∧ -(4/5) ≤ b ∧ b+B ≤ 4/5 ∧ a+b*s=c := by
  unfold loss at size
  by_cases cut : c+4/5*s+A ≤ 206/5
  · exact ⟨c+4/5*s,-(4/5),by linarith,cut,le_rfl,by linarith,by ring⟩
  refine ⟨206/5-A,(c-(206/5-A))/s,by linarith,by linarith,
    (le_div_iff₀ sp).mpr (by linarith),?_,?_⟩
  · apply (le_sub_iff_add_le).mp
    exact (div_le_iff₀ sp).mpr (by nlinarith)
  · rw [div_mul_cancel₀ _ sp.ne'];ring

theorem sweep (s t : Cmd) (p q : Point) (sp : cap < s.val)
    {A B : ℝ} (ap : 0 ≤ A) (bp : 0 ≤ B) (size : A+B=loss)
    (other : |A+B*t.val| ≤ noise2) (large : noise2 ≤ A+s.val*B)
    (extra : A+s.val*B-noise2 ≤ 2*loss*(s.val-cap)) :
    witness s t p q := by
  have ub := (abs_le.mp s.property).2
  obtain ⟨c,l,h,key⟩ := Sweep.collision (h:=half)
    (L:=194/5-4/5*s.val) (H:=206/5+4/5*s.val)
    p.z (by norm_num [noise2]) large
    (by unfold cap at sp;unfold loss at size;nlinarith)
    (by unfold cap at sp extra;unfold half;unfold loss at extra;linarith)
  obtain ⟨a,b,al,ah,bl,bh,e⟩ := start (by unfold cap at sp; linarith : 0 < s.val) ap bp size l h
  let x : X := ⟨(a,b),⟨al,by dsimp;linarith,abs_le.mpr ⟨bl,by dsimp;linarith⟩⟩⟩
  let y : X := ⟨(a+A,b+B),⟨by dsimp;linarith,ah,abs_le.mpr ⟨by dsimp;linarith,bh⟩⟩⟩
  refine ⟨x,y,?_,?_,?_⟩
  · change |a-(a+A)|+|b-(b+B)|=loss
    rw [abs_of_nonpos (by linarith : a-(a+A) ≤ 0),abs_of_nonpos (by linarith : b-(b+B) ≤ 0)]
    linarith
  · apply (Sweep.dominance p (valid_all x (h:=half) (by norm_num [half]) s)
      (valid_all y (h:=half) (by norm_num [half]) s)).trans
    rw [show center x.val s = c from e,
      show center y.val s = c+(A+s.val*B) by dsimp [center,y];nlinarith]
    exact key
  · apply small
    rw [show center x.val t-center y.val t = -(A+B*t.val) by dsimp [center,x,y];ring,abs_neg]
    exact other

theorem sorted (s t : Cmd) (p q : Point) (order : |t.val| ≤ s.val) :
    witness s t p q := by
  have tb := abs_le.mp order
  have sp := (abs_nonneg _).trans order
  have ub := (abs_le.mp s.property).2
  by_cases bound : s.val ≤ cap
  · apply direct s t p q 0 loss (by norm_num [loss])
    all_goals unfold cap at bound; unfold noise2 loss; rw [abs_le]; constructor <;> linarith
  by_cases same : 0 ≤ t.val
  · apply direct s t p q (loss/2) (-(loss/2)) (by norm_num [loss])
    all_goals unfold noise2 loss; rw [abs_le]; constructor <;> linarith
  have lt : cap < s.val := lt_of_not_ge bound
  by_cases low : -t.val ≤ cap
  · apply sweep s t p q lt (A:=0) (B:=loss) le_rfl (by norm_num [loss]) (by ring)
    · unfold cap at low;unfold noise2 loss; rw [abs_le];constructor <;> linarith
    · unfold cap at lt;unfold noise2 loss;linarith
    · unfold cap at lt;unfold noise2 loss cap;linarith
  let A := (-t.val*loss-noise2)/(1-t.val)
  let B := loss-A
  have pos : 0 < 1-t.val := by linarith
  have eq : A*(1-t.val) = -t.val*loss-noise2 := div_mul_cancel₀ _ pos.ne'
  have ap : 0 ≤ A := div_nonneg (by unfold cap at low;unfold loss noise2;linarith) pos.le
  have smallA : A ≤ s.val*loss-noise2 := by
    unfold loss noise2 at eq ⊢
    nlinarith [mul_nonpos_of_nonneg_of_nonpos ap (le_of_not_ge same)]
  have bp : 0 ≤ B := by unfold B;unfold loss noise2 at smallA;unfold loss;linarith
  apply sweep s t p q lt ap bp (by unfold B;ring)
  · rw [show A+B*t.val = -noise2 by unfold B;nlinarith,abs_neg,
        abs_of_nonneg (by norm_num [noise2] : 0 ≤ noise2)]
  · unfold B
    unfold cap at lt;unfold loss noise2
    nlinarith [mul_le_of_le_one_left ap ub]
  · unfold B
    unfold loss noise2 at smallA
    unfold cap noise2 loss
    nlinarith [mul_nonneg sp ap]

def flip (s : Cmd) : Cmd := ⟨-s.val,by rw [abs_neg]; exact s.property⟩
def mirror (x : X) : X := ⟨(x.val.1,-x.val.2),
  ⟨x.property.1,x.property.2.1,by dsimp;rw [abs_neg]; exact x.property.2.2⟩⟩

theorem ordered (s t : Cmd) (p q : Point) (order : |t.val| ≤ |s.val|) :
    witness s t p q := by
  by_cases pos : 0 ≤ s.val
  · rw [abs_of_nonneg pos] at order
    exact sorted s t p q order
  rw [abs_of_nonpos (le_of_not_ge pos)] at order
  obtain ⟨x,y,g,l,r⟩ := sorted (flip s) (flip t) p q (by
    change |-t.val| ≤ -s.val;rw [abs_neg];exact order)
  have same (v : X) (u : Cmd) (a : Point) :
      truth half (mirror v) (u,a) = truth half v (flip u,a) := by
    change near half (v.val.1 + -v.val.2*u.val) a = near half (v.val.1+v.val.2*(-u.val)) a
    rw [neg_mul,mul_neg]
  refine ⟨mirror x,mirror y,?_,?_,?_⟩
  · change |x.val.1-y.val.1|+|-x.val.2- -y.val.2|=loss
    rw [show -x.val.2- -y.val.2 = -(x.val.2-y.val.2) by ring,abs_neg]
    exact g
  · unfold close;rw [same,same];exact l
  · unfold close;rw [same,same];exact r

theorem any_pair (s t : Cmd) (p q : Point) : witness s t p q := by
  rcases le_total |t.val| |s.val| with h|h
  · exact ordered s t p q h
  obtain ⟨x,y,d,f,g⟩ := ordered t s q p h
  exact ⟨x,y,d,g,f⟩

theorem lower (s t : Cmd) (p q : Point) {eps : ℝ}
    (ok : adequate (fun i : Bool => fun x => if i then truth half x (t,q)
      else truth half x (s,p)) (fun _ => 1/100) (truth half) eps) : 8/425 ≤ eps := by
  obtain ⟨x,y,g,l,r⟩ := any_pair s t p q
  have k := (criterion _ _ _ _).mp ok x y (by
    intro i
    rw [show (2:ℝ)*(1/100) = noise2 by norm_num [noise2]]
    cases i
    · exact l
    · exact r)
  have lo := (task_metric (valid_all x (h:=half) (by norm_num [half]))
     (valid_all y (h:=half) (by norm_num [half]))).mp k
  rw [g,min_eq_right (show loss ≤ half by norm_num [loss,half])] at lo
  unfold loss at lo
  linarith

end MinimaxPair
end

#print axioms MinimaxPair.small
#print axioms MinimaxPair.direct
#print axioms MinimaxPair.start
#print axioms MinimaxPair.sweep
#print axioms MinimaxPair.sorted
#print axioms MinimaxPair.ordered
#print axioms MinimaxPair.any_pair
#print axioms MinimaxPair.lower
