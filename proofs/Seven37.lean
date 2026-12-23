import First37
namespace Seven37
open First37
inductive W where | A | B | C | D | E | F | G deriving DecidableEq
inductive T where | jf | jb | d1 | d2 | d3 | d4 | x1 | x2 | y2 | aux | fallback deriving DecidableEq
open W T
def good (w : W) : Bool := w == A || w == C
/-- 10 encodes an unavailable height. jf and jb include their complements.
    aux is constant on this subfamily. fallback gives a unique index. -/
def row (w : W) : Nat × Nat × Nat × Nat × Nat × Nat × Nat × Nat × Nat :=
  match w with
  | A => (1,1,4,10,1,10,1,3,0)
  | B => (1,1,9,10,7,10,3,3,1)
  | C => (1,0,4,10,10,5,1,2,2)
  | D => (1,0,4,10,10,5,1,3,3)
  | E => (1,0,7,10,10,5,2,2,4)
  | F => (0,1,10,9,1,10,0,3,5)
  | G => (0,0,10,7,10,5,1,2,6)
def see (w : W) (t : T) : Nat :=
  let (u,v,a,b,c,d,x,y,k) := row w
  match t with
  | jf => u | jb => v | d1 => a | d2 => b | d3 => c | d4 => d
  | x1 => x/2 | x2 => x | y2 => y | aux => 0 | fallback => k
def hit (s : List T) (t : T) : Nat := if t ∈ s then 1 else 0
/-- Undercharges duplicates, constant fields and a lone Y1. X2 includes X1. -/
def under (s : List T) : Prop :=
  let p := hit s
  p jf + p jb + 2*(p d1+p d2+p d3+p d4) +
    max (p x1) (p x2) + p x2 + 5*p y2 + 12*p fallback ≤ 7
theorem need {s : List T} {i j : W} (ok : proofAt see good i s)
    (h : good j ≠ good i) :
    ∃ q, 1 ≤ hit s q ∧ see i q ≠ see j q := by
  apply Classical.byContradiction
  intro hn
  apply h
  apply ok j
  intro q hq
  exact Classical.byContradiction (fun hne => hn ⟨q,by simp [hit,hq],hne⟩)
set_option maxHeartbeats 2000000
theorem cpath {s : List T} (v : under s) (ok : proofAt see good C s) :
    y2 ∈ s ∧ jb ∉ s ∧ d3 ∉ s ∧ d4 ∉ s ∧ fallback ∉ s := by
  have eqD : 1 ≤ hit s y2 ∨ 1 ≤ hit s fallback := by
    obtain ⟨q,u,r⟩ := need (j:=D) ok (by decide)
    cases q <;> first | (solve | exfalso; exact r rfl) | exact .inl u | exact .inr u
  have eqE : 1 ≤ hit s d1 ∨ 1 ≤ hit s x1 ∨ 1 ≤ hit s x2 ∨ 1 ≤ hit s fallback := by
    obtain ⟨q,u,r⟩ := need (j:=E) ok (by decide)
    cases q <;> first | (solve | exfalso; exact r rfl) | (solve | exact .inl u | exact .inr (.inl u) | exact .inr (.inr (.inl u)) | exact .inr (.inr (.inr u)))
  have eqG : 1 ≤ hit s jf ∨ 1 ≤ hit s d1 ∨ 1 ≤ hit s d2 ∨ 1 ≤ hit s fallback := by
    obtain ⟨q,u,r⟩ := need (j:=G) ok (by decide)
    cases q <;> first | (solve | exfalso; exact r rfl) | (solve | exact .inl u | exact .inr (.inl u) | exact .inr (.inr (.inl u)) | exact .inr (.inr (.inr u)))
  unfold under at v
  have hh : hit s y2 ≥ 1 ∧ hit s jb = 0 ∧ hit s d3 = 0 ∧ hit s d4 = 0 ∧ hit s fallback = 0 := by omega
  constructor
  · apply Classical.byContradiction
    intro h
    simp [hit,h] at hh
  · simpa [hit] using hh.2

theorem apath {s : List T} (v : under s) (ok : proofAt see good A s) : y2 ∉ s := by
  have eqB : 1 ≤ hit s d1 ∨ 1 ≤ hit s d3 ∨ 1 ≤ hit s x1 ∨ 1 ≤ hit s x2 ∨ 1 ≤ hit s fallback := by
    obtain ⟨q,u,r⟩ := need (j:=B) ok (by decide)
    cases q <;> first | (solve | exfalso; exact r rfl) | (solve | exact .inl u | exact .inr (.inl u) | exact .inr (.inr (.inl u)) | exact .inr (.inr (.inr (.inl u))) | exact .inr (.inr (.inr (.inr u))))
  have eqD : 1 ≤ hit s jb ∨ 1 ≤ hit s d3 ∨ 1 ≤ hit s d4 ∨ 1 ≤ hit s fallback := by
    obtain ⟨q,u,r⟩ := need (j:=D) ok (by decide)
    cases q <;> first | (solve | exfalso; exact r rfl) | (solve | exact .inl u | exact .inr (.inl u) | exact .inr (.inr (.inl u)) | exact .inr (.inr (.inr u)))
  have eqF : 1 ≤ hit s jf ∨ 1 ≤ hit s d1 ∨ 1 ≤ hit s d2 ∨ 1 ≤ hit s x2 ∨ 1 ≤ hit s fallback := by
    obtain ⟨q,u,r⟩ := need (j:=F) ok (by decide)
    cases q <;> first | (solve | exfalso; exact r rfl) | (solve | exact .inl u | exact .inr (.inl u) | exact .inr (.inr (.inl u)) | exact .inr (.inr (.inr (.inl u))) | exact .inr (.inr (.inr (.inr u))))
  unfold under at v
  intro hy
  have : hit s y2 = 1 := by simp [hit,hy]
  omega

theorem seven (t : Tree T Nat) (ok : ∀ w, (walk see w t).2 = good w) :
    ¬ ∀ w, under (walk see w t).1 := by
  apply obstruction see good under C A _ _ t ok
  · intro s v h ha
    have := ha y2 (cpath v h).1
    exact (by decide : see C y2 ≠ see A y2) this
  · intro q h a b
    obtain ⟨s,v,u,r⟩ := a
    obtain ⟨j,w,k,l⟩ := b
    obtain ⟨_,p1,p2,p3,p4⟩ := cpath v u
    have p5 := apath w k
    cases q <;> first | exact h rfl | exact p1 r | exact p2 r | exact p3 r | exact p4 r | exact p5 l
end Seven37
#print axioms Seven37.need
#print axioms Seven37.cpath
#print axioms Seven37.apath
#print axioms Seven37.seven
