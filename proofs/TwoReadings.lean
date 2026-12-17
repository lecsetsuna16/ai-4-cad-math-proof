import GeometryBoundary

/-!
Round 6. Geometric and combinatorial certificates for two probes.
The final Vertex Cover reduction (in particular the identification of all
grid vertices with machine states) is given as a written proof in the report.
This file verifies the lemmas specified in that report.
-/
set_option autoImplicit false
noncomputable section
open Finset
open scoped Classical
namespace TwoReadings

section Plane
abbrev Point := Bool → ℝ

def close (a b : Point) (k : ℝ) := ∀ i, |a i - b i| ≤ k

def between (a b x : Point) :=
  ∃ t : ℝ, 0 ≤ t ∧ t ≤ 1 ∧ ∀ i, x i = (1-t)*a i + t*b i

theorem split_close {a b x : Point} {k : ℝ} (h : close a b k)
    (seg : between a b x) :
    ∃ r : ℝ, close a x r ∧ close b x (k-r) := by
  obtain ⟨t,lo,hi,e⟩ := seg
  refine ⟨t*k,?_,?_⟩
  · intro i
    have eq : a i - x i = t*(a i-b i) := by rw [e i]; ring
    rw [eq,abs_mul,abs_of_nonneg lo]
    exact mul_le_mul_of_nonneg_left (h i) lo
  · intro i
    have eq : b i - x i = (1-t)*(b i-a i) := by rw [e i]; ring
    have pos := sub_nonneg.mpr hi
    rw [eq,abs_mul,abs_of_nonneg pos,abs_sub_comm,show k-t*k=(1-t)*k by ring]
    exact mul_le_mul_of_nonneg_left (h i) pos

theorem via_point {a b x : Point} {r s : ℝ} (h : close a x r) (g : close b x s) :
    close a b (r+s) := by
  intro i
  have u := abs_le.mp (h i)
  have v := abs_le.mp (g i)
  exact abs_le.mpr ⟨by linarith,by linarith⟩

/-- Includes crossings, tangencies, overlap, shared coordinates and zero-length
segments. Only the same-side separations are strict. -/
theorem no_cross {a b c d x : Point} {k : ℝ} (h : close a b k) (g : close c d k)
    (sep1 : ¬close a c k) (sep2 : ¬close b d k)
    (ab : between a b x) (cd : between c d x) : False := by
  obtain ⟨r,ha,hb⟩ := split_close h ab
  obtain ⟨s,hc,hd⟩ := split_close g cd
  rcases le_total (r+s) k with le|le
  · exact sep1 (fun i => (via_point ha hc i).trans le)
  · exact sep2 (fun i => (via_point hb hd i).trans (by linarith))

theorem coincident_isolated {a b c : Point} {k : ℝ} (eq : a = b)
    (sep : ¬close b c k) : ¬close a c k := by
  rwa [eq]

theorem diamond (x y r : ℝ) :
    (|x+y| ≤ r ∧ |x-y| ≤ r) ↔ |x|+|y| ≤ r := by
  rw [abs_le,abs_le]
  rcases le_total 0 x with hx|hx <;> rcases le_total 0 y with hy|hy
  · rw [abs_of_nonneg hx,abs_of_nonneg hy]
    constructor
    · rintro ⟨a,b⟩; linarith
    · intro h; constructor <;> constructor <;> linarith
  · rw [abs_of_nonneg hx,abs_of_nonpos hy]
    constructor
    · rintro ⟨a,b⟩; linarith
    · intro h; constructor <;> constructor <;> linarith
  · rw [abs_of_nonpos hx,abs_of_nonneg hy]
    constructor
    · rintro ⟨a,b⟩; linarith
    · intro h; constructor <;> constructor <;> linarith
  · rw [abs_of_nonpos hx,abs_of_nonpos hy]
    constructor
    · rintro ⟨a,b⟩; linarith
    · intro h; constructor <;> constructor <;> linarith

abbrev Grid := ℤ × ℤ
def probe (h : ℝ) (p : Grid) : Point
  | false => h + 4/5*((p.1:ℝ)+p.2)
  | true => h + 4/5*((p.1:ℝ)-p.2)

def taxi (p q : Grid) := |p.1-q.1|+|p.2-q.2|

/-- 4/5 of the pair threshold per grid unit. The integer gap eliminates
all accidental edges, including diagonal neighbors in the original grid. -/
theorem grid_exact (h : ℝ) (p q : Grid) :
    close (probe h p) (probe h q) 1 ↔ taxi p q ≤ 1 := by
  let x := (4:ℝ)/5 * ((p.1:ℝ)-q.1)
  let y := (4:ℝ)/5 * ((p.2:ℝ)-q.2)
  have hd : close (probe h p) (probe h q) 1 ↔ |x+y| ≤ 1 ∧ |x-y| ≤ 1 := by
    have h0 : probe h p false - probe h q false = x+y := by
      simp only [probe,x,y]; ring
    have h1 : probe h p true - probe h q true = x-y := by
      simp only [probe,x,y]; ring
    simp only [close,Bool.forall_bool,h0,h1]
  rw [hd,diamond]
  have d : |x|+|y| = (4:ℝ)/5 * (taxi p q : ℝ) := by
    simp only [x,y,taxi,Int.cast_add,Int.cast_abs,Int.cast_sub,abs_mul]
    rw [abs_of_nonneg (by norm_num : (0:ℝ) ≤ 4/5)]
    ring
  rw [d]
  constructor
  · intro a
    by_contra hn
    have g : (2:ℝ) ≤ (taxi p q : ℝ) := by exact_mod_cast (show 2 ≤ taxi p q by omega)
    linarith
  · intro a
    have g : (taxi p q : ℝ) ≤ 1 := by exact_mod_cast a
    linarith

theorem parity_separation (p q : Grid) (ne : p ≠ q)
    (side : (p.1+p.2)%2 = (q.1+q.2)%2) : 1 < taxi p q := by
  have hh : p.1 ≠ q.1 ∨ p.2 ≠ q.2 := by
    by_contra h
    exact ne (Prod.ext (by tauto) (by tauto))
  unfold taxi
  rw [abs_eq_max_neg,abs_eq_max_neg]
  omega

/-- All grid copies lie in bands y = 6*k+t with 0 ≤ t ≤ 2. -/
def band (k i t : ℤ) : Grid := (i,6*k+t)
def push (p : Grid) : Grid := (p.1,p.2%6)

theorem bands_apart (k l i j t u : ℤ) (ne : k ≠ l)
    (ht : 0 ≤ t ∧ t ≤ 2) (hu : 0 ≤ u ∧ u ≤ 2) :
    4 ≤ taxi (band k i t) (band l j u) := by
  unfold taxi band
  simp only [abs_eq_max_neg]
  omega

theorem within_band (k i j t u : ℤ) :
    taxi (band k i t) (band k j u) = taxi (i,t) (j,u) := by
  simp [band,taxi]

theorem lands (k i t : ℤ) (ht : 0 ≤ t ∧ t ≤ 2) :
    push (band k i t) = (i,t) := by
  simp only [push,band,Prod.mk.injEq,true_and]
  omega

theorem push_idem (p : Grid) : push (push p) = push p := by
  simp [push]

theorem push_parity (p : Grid) : ((push p).1+(push p).2)%2 = (p.1+p.2)%2 := by
  simp only [push]; omega

end Plane
-- Paths below.

section Paths

/- Each row for a graph edge (u,v), d=v-u, is an alternating path:
   R0 - L0 - R1 - L1 - ... - Rd - Ld - R(d+1).
The extreme edges (slot numbers 0 and d+1 on the right)
are enabled only when the corresponding vertex was selected. -/

def Row (d : ℕ) (l r : Prop) (T : Finset (ℕ × ℕ)) : Prop :=
  (∀ e ∈ T, e.1 ≤ d ∧ (e.2 = e.1 ∨ e.2 = e.1+1) ∧
    (e.2 = 0 → l) ∧ (e.2 = d+1 → r)) ∧
  Set.InjOn Prod.fst (↑T : Set (ℕ × ℕ)) ∧ Set.InjOn Prod.snd (↑T : Set (ℕ × ℕ))

def hits (l r : Prop) : ℕ := if l ∨ r then 1 else 0

theorem row_upper {d : ℕ} {l r : Prop} {T : Finset (ℕ × ℕ)} (h : Row d l r T) :
    T.card ≤ d + hits l r := by
  unfold hits
  split
  · rw [← card_image_of_injOn h.2.1]
    have sub : T.image Prod.fst ⊆ range (d+1) := by
      intro v hv
      obtain ⟨e,he,rfl⟩ := mem_image.mp hv
      exact mem_range.mpr (Nat.lt_succ_of_le (h.1 e he).1)
    simpa using card_le_card sub
  · rename_i ne
    have sub : T.image Prod.snd ⊆ (range d).image Nat.succ := by
      intro v hv
      obtain ⟨e,he,rfl⟩ := mem_image.mp hv
      obtain ⟨a,b,c,f⟩ := h.1 e he
      have g : e.2 ≠ 0 := fun z => ne (.inl (c z))
      have k : e.2 ≠ d+1 := fun z => ne (.inr (f z))
      exact mem_image.mpr ⟨e.2-1,mem_range.mpr (by omega),by omega⟩
    rw [← card_image_of_injOn h.2.2]
    exact (card_le_card sub).trans (card_image_le.trans (by simp))

def diagonal (n a b : ℕ) := (range n).image (fun i => (i+a,i+b))

theorem diag_size (n a b : ℕ) : (diagonal n a b).card = n := by
  unfold diagonal
  have inj : Function.Injective (fun i : ℕ => (i+a,i+b)) := by
    intro i j h
    exact Nat.add_right_cancel (Prod.mk.inj h).1
  rw [card_image_of_injective _ inj,card_range]

theorem diag_match (n a b : ℕ) :
    Set.InjOn Prod.fst (↑(diagonal n a b) : Set (ℕ × ℕ)) ∧
    Set.InjOn Prod.snd (↑(diagonal n a b) : Set (ℕ × ℕ)) := by
  constructor <;> intro e he f hf eq <;>
    obtain ⟨i,_,rfl⟩ := mem_image.mp he <;>
    obtain ⟨j,_,rfl⟩ := mem_image.mp hf <;>
    simp at eq <;> rw [eq]

theorem row_exact (d : ℕ) (l r : Prop) :
    ∃ T, Row d l r T ∧ T.card = d + hits l r := by
  by_cases hl : l
  · refine ⟨diagonal (d+1) 0 0,⟨?_,diag_match ..⟩,by simp [diag_size,hits,hl]⟩
    intro e he
    obtain ⟨i,h,rfl⟩ := mem_image.mp he
    have hi := mem_range.mp h
    exact ⟨by dsimp; omega, .inl rfl, fun _ => hl, fun g => by dsimp at g; omega⟩
  by_cases hr : r
  · refine ⟨diagonal (d+1) 0 1,⟨?_,diag_match ..⟩,by simp [diag_size,hits,hr]⟩
    intro e he
    obtain ⟨i,h,rfl⟩ := mem_image.mp he
    have hi := mem_range.mp h
    exact ⟨by dsimp; omega, .inr rfl, fun g => by dsimp at g; omega, fun _ => hr⟩
  · refine ⟨diagonal d 1 1,⟨?_,diag_match ..⟩,by simp [diag_size,hits,hl,hr]⟩
    intro e he
    obtain ⟨i,h,rfl⟩ := mem_image.mp he
    have hi := mem_range.mp h
    exact ⟨by dsimp; omega, .inl rfl, fun g => by dsimp at g; omega, fun g => by dsimp at g; omega⟩

/-- Coordinates relative to the first even column of a path. The right
index 0 is the left leaf; index d+1 is the right leaf. -/
def rowRight (d j : ℕ) : Grid :=
  if j = 0 then (0,1) else if j = d+1 then (2*(d:ℤ),1) else (2*(j:ℤ)-1,0)

theorem path_edges {d i j : ℕ} (hi : i ≤ d) :
    taxi (2*(i:ℤ),0) (rowRight d j) ≤ 1 ↔ j = i ∨ j = i+1 := by
  unfold rowRight
  split_ifs <;> simp only [taxi,abs_eq_max_neg] <;> omega

/-- A vertical or horizontal unit step cannot go across two grid cells. -/
theorem grid_neighbours (x y x' y' : ℤ) (ne : (x,y) ≠ (x',y')) :
    taxi (x,y) (x',y') ≤ 1 ↔
    (x = x' ∧ (y = y'+1 ∨ y' = y+1)) ∨ (y = y' ∧ (x = x'+1 ∨ x' = x+1)) := by
  simp only [taxi,abs_eq_max_neg,ne_eq,Prod.mk.injEq] at *
  omega

end Paths
-- Accounting below.

section Accounting
variable {J E A : Type} [Fintype E] [Fintype A]
variable (u v : E → J) (d : E → ℕ)

def Cover (S : Finset J) : Prop := ∀ e, u e ∈ S ∨ v e ∈ S
def Miss (S : Finset J) : Finset E :=
  univ.filter (fun e => ¬(u e ∈ S ∨ v e ∈ S))

theorem repair (S : Finset J) :
    ∃ C, Cover u v C ∧ C.card ≤ S.card + (Miss u v S).card := by
  refine ⟨S ∪ (Miss u v S).image u,?_,
    (card_union_le _ _).trans (Nat.add_le_add_left card_image_le _)⟩
  intro e
  by_cases t : u e ∈ S ∨ v e ∈ S
  · exact t.imp (fun h => mem_union_left _ h) (fun h => mem_union_left _ h)
  · exact .inl (mem_union_right _ (mem_image_of_mem u (mem_filter.mpr ⟨mem_univ _,t⟩)))

def upCount (A : Type) [Fintype A] :=
  2*Fintype.card A + ∑ e, (2*d e + 3)
def baseCost (A : Type) [Fintype A] :=
  2*Fintype.card A + ∑ e, (d e + 2)

theorem count_eq (S : Finset J) :
    upCount d A =
    baseCost d A + (∑ e, (d e + hits (u e ∈ S) (v e ∈ S))) + (Miss u v S).card := by
  have aux : (∑ e, hits (u e ∈ S) (v e ∈ S)) + (Miss u v S).card =
      Fintype.card E := by
    have a : (Miss u v S).card =
        ∑ e, if ¬ (u e ∈ S ∨ v e ∈ S) then (1:ℕ) else 0 := by
      simp [Miss]
    rw [a,← sum_add_distrib]
    calc
      _ = ∑ _e : E, (1:ℕ) := by
        apply sum_congr rfl
        intro e _
        unfold hits
        split_ifs <;> simp_all
      _ = _ := by simp
  unfold upCount baseCost
  rw [sum_add_distrib,sum_add_distrib,sum_add_distrib,← Finset.mul_sum]
  simp only [sum_const,card_univ,smul_eq_mul]
  omega

/- The abstract problem has one ordinary-edge set D, one selector set S,
a subset H of paid guard edges and one local matching T e per graph edge.
Each internal row edge has its actual ordinary-edge requirement link.
unpaid counts uncovered bottom vertices. This is the layer-budget interface:
identifying the generated spatial instances with these constraints is a
separate written argument, not presumed to be machine-checked here. -/
variable (link : E → ℕ → ℕ → A)
variable (unpaid : Finset A → Finset J → ℕ)

def RowOK (D : Finset A) (S : Finset J) (e : E) (T : Finset (ℕ × ℕ)) : Prop :=
  Row (d e) (u e ∈ S) (v e ∈ S) T ∧
  ∀ f ∈ T, 0 < f.2 → f.2 ≤ d e → link e f.1 f.2 ∈ D

def Budget (n : ℕ) : Prop :=
  ∃ (D : Finset A) (S : Finset J) (H : Finset A) (T : E → Finset (ℕ × ℕ)),
    H ⊆ D ∧ (∀ e, RowOK u v d link D S e (T e)) ∧
    D.card + S.card + unpaid D S + upCount d A ≤ n + H.card + ∑ e, (T e).card

/-- Lower bound: no assumption that all backbone edges have been bought.
A missing ordinary edge loses its guard. -/
theorem decode (n : ℕ) (h : Budget u v d link unpaid n) :
    ∃ C, Cover u v C ∧ baseCost d A + C.card ≤ n := by
  obtain ⟨D,S,H,T,sub,rows,price⟩ := h
  obtain ⟨C,c,le⟩ := repair u v S
  have a := card_le_card sub
  have b : (∑ e, (T e).card) ≤ ∑ e, (d e + hits (u e ∈ S) (v e ∈ S)) :=
    sum_le_sum fun e _ => row_upper (rows e).1
  have z := count_eq (A:=A) u v d S
  exact ⟨C,c,by omega⟩

/-- Upper bound: buy every ordinary edge and one selector per cover vertex.
The row matchings are on mutually disjoint spatial bands. -/
theorem encode (free : ∀ S, unpaid univ S = 0)
    (n : ℕ) (h : ∃ C, Cover u v C ∧ baseCost d A + C.card ≤ n) :
    Budget u v d link unpaid n := by
  obtain ⟨C,c,le⟩ := h
  have ex (e : E) := row_exact (d e) (u e ∈ C) (v e ∈ C)
  let T (e : E) := (ex e).choose
  refine ⟨univ,C,univ,T,Subset.rfl,?_,?_⟩
  · exact fun e => ⟨(ex e).choose_spec.1,fun _ _ _ _ => mem_univ _⟩
  · have eq : (∑ e, (T e).card) = ∑ e, (d e + hits (u e ∈ C) (v e ∈ C)) :=
      sum_congr rfl (fun e _ => (ex e).choose_spec.2)
    have noMiss : Miss u v C = ∅ := by
      exact eq_empty_of_forall_notMem (fun e he => (mem_filter.mp he).2 (c e))
    have a := count_eq (A:=A) u v d C
    rw [noMiss,card_empty] at a
    rw [free,eq]
    omega

theorem exact_budget (free : ∀ S, unpaid univ S = 0) (n : ℕ) :
    Budget u v d link unpaid n ↔ ∃ C, Cover u v C ∧ baseCost d A + C.card ≤ n :=
  ⟨decode u v d link unpaid n,encode u v d link unpaid free n⟩

theorem decision (free : ∀ S, unpaid univ S = 0) (k : ℕ) :
    Budget u v d link unpaid (baseCost d A + k) ↔
      ∃ C, Cover u v C ∧ C.card ≤ k := by
  simp only [exact_budget u v d link unpaid free,Nat.add_le_add_iff_left]

end Accounting
/- More geometric checks. The following descriptions apply inside one band. -/
def comb (m : ℤ) (p : Grid) : Prop :=
  0 ≤ p.1 ∧ p.1 ≤ 2*m-2 ∧
    (p.2 = 0 ∨ (p.1 % 2 = 0 ∧ (p.2 = 1 ∨ p.2 = 2)))

def successive (a b : ℤ) : Prop := a = b+1 ∨ b = a+1

theorem comb_edges (m : ℤ) (p q : Grid) (hp : comb m p) (hq : comb m q) (ne : p ≠ q) :
    taxi p q ≤ 1 ↔
    (p.2 = 0 ∧ q.2 = 0 ∧ successive p.1 q.1) ∨
    (p.1 = q.1 ∧ p.1 % 2 = 0 ∧ successive p.2 q.2) := by
  rcases p with ⟨x,y⟩
  rcases q with ⟨z,t⟩
  rw [grid_neighbours x y z t ne]
  simp only [comb,successive] at *
  omega

theorem translate_x (k : ℤ) (x y : Grid) :
    taxi (k+x.1,x.2) (k+y.1,y.2) = taxi x y := by simp [taxi]

theorem folded_compatible (h : ℝ) (k l i j t u : ℤ)
    (ht : 0 ≤ t ∧ t ≤ 2) (hu : 0 ≤ u ∧ u ≤ 2)
    (c : close (probe h (band k i t)) (probe h (band l j u)) 1) :
    close (probe h (push (band k i t))) (probe h (push (band l j u))) 1 := by
  rw [grid_exact] at c ⊢
  have eq : k = l := by
    by_contra ne
    have z := bands_apart k l i j t u ne ht hu
    omega
  subst l
  rw [lands _ _ _ ht,lands _ _ _ hu]
  rwa [within_band] at c

theorem affine_interior (a b c d t k : ℝ) (ht : 0 ≤ t ∧ t ≤ 1)
    (h : |a-c| ≤ k) (g : |b-d| ≤ k) :
    |((1-t)*a+t*b)-((1-t)*c+t*d)| ≤ k :=
  GeometryBoundary.blend_bound ⟨t,ht⟩ h g

/-- Direct interface to the previous machine theorem. At normalized tolerance
1/2 the safety test on the realized instances is exactly grid adjacency. -/
theorem layer_grid {V : Bool → Type} {Y : Type} [∀ b, Fintype (V b)]
    (p : EditMemory.Problem Bool V Y Unit Bool)
    (tr : Coupled.Trim p) (sep : EditMemory.Separated p)
    (id : GeometryBoundary.idem p) (s : GeometryBoundary.noForced p)
    (pt : ∀ b, V b → Grid) (h : ℝ)
    (task : ∀ b v, p.task b v = probe h (pt b v)) (tol : p.tol = 1/2) (n : ℕ) :
    EditMemory.Feasible p n ↔ ∃ D T : Finset (Coupled.Pair V),
      (∀ e ∈ D, GeometryBoundary.fixed p e ∧ taxi (pt false e.1) (pt true e.2) ≤ 1) ∧
      (∀ e ∈ T, taxi (pt false e.1) (pt true e.2) ≤ 1 ∧ Coupled.step p () e ∈ D ∧
        p.edit false e.1 () ≠ e.1 ∧ p.edit true e.2 () ≠ e.2) ∧
      Set.InjOn Prod.fst (↑T : Set (Coupled.Pair V)) ∧
      Set.InjOn Prod.snd (↑T : Set (Coupled.Pair V)) ∧ Coupled.price D ≤ n + T.card := by
  have eq (e : Coupled.Pair V) :
      Coupled.safe p e ↔ taxi (pt false e.1) (pt true e.2) ≤ 1 := by
    rw [← grid_exact h]
    simp only [Coupled.safe,task,tol,show (2:ℝ)*(1/2) = 1 by norm_num,close]
  rw [GeometryBoundary.layer_budget p tr sep id s n]
  simp only [GeometryBoundary.bottom,GeometryBoundary.topMatch,eq,and_assoc]

end TwoReadings
end
-- Audit.
#print axioms TwoReadings.split_close
#print axioms TwoReadings.via_point
#print axioms TwoReadings.no_cross
#print axioms TwoReadings.coincident_isolated
#print axioms TwoReadings.diamond
#print axioms TwoReadings.grid_exact
#print axioms TwoReadings.parity_separation
#print axioms TwoReadings.bands_apart
#print axioms TwoReadings.within_band
#print axioms TwoReadings.lands
#print axioms TwoReadings.push_idem
#print axioms TwoReadings.push_parity
#print axioms TwoReadings.row_upper
#print axioms TwoReadings.diag_size
#print axioms TwoReadings.diag_match
#print axioms TwoReadings.row_exact
#print axioms TwoReadings.path_edges
#print axioms TwoReadings.grid_neighbours
#print axioms TwoReadings.repair
#print axioms TwoReadings.count_eq
#print axioms TwoReadings.decode
#print axioms TwoReadings.encode
#print axioms TwoReadings.exact_budget
#print axioms TwoReadings.decision
#print axioms TwoReadings.comb_edges
#print axioms TwoReadings.translate_x
#print axioms TwoReadings.folded_compatible
#print axioms TwoReadings.affine_interior
#print axioms TwoReadings.layer_grid
