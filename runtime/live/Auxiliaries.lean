-- What a compiled tactic leaves behind has to be Lean's: names, numbers and the variables it sees.
-- `simp` uses the theorem `pick.congr_simp` that `grind` has declared.
def pick (n : Nat) (h : 0 < n) : Nat := n
theorem declares (a b : Nat) (h : a = b) (p : 0 < a) (q : 0 < b) : pick a p = pick b q := by grind
theorem reuses (a b : Nat) (h : a = b) (p : 0 < a) : pick a p = pick b (h ▸ p) := by simp [h]
-- The splitter that `split` makes counts once, so the proof of `two` has the number 2.
def one (a b : Nat) (h : a ≤ b) : { f : Nat → Nat // ∀ n, a ≤ f n } :=
  ⟨fun n => match n with | 0 => a | _ => b, fun n => by grind⟩
def two (a b : Nat) (h : a ≤ b) : { f : Nat → Nat // ∀ n, a ≤ f n } :=
  ⟨fun n => match n with | 0 => a | _ => b, fun n => by dsimp only; split <;> omega⟩
theorem numbered (a b : Nat) (h : a ≤ b) (n : Nat) : a ≤ (two a b h).1 n := two._proof_2 a b h n
-- The macros name section variables, and the mirror has to give these the same unique names.
structure N (R : Type) where
  val : R
variable {R E : Type} [Add R] (n : Nat)
local macro "NR" : term => `(N R)
theorem first (x y : NR) (h : x = y) : y = x := by grind
variable (S : Type) (z : NR)
local macro "all" : term => `((z, S, n))
theorem second (a b : Nat) (h : a = b) : b = a := by grind
