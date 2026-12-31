-- The mirror adds the plain definitions without elaborating them again.
def double (n : Nat) : Nat := n + n
abbrev Even (n : Nat) : Prop := ∃ k, n = double k
@[inline] def small (n : Nat) (h : n < 5) : Fin 10 := ⟨n, by omega⟩
noncomputable def pick (p : Nat → Prop) (h : ∃ n, p n) : Nat := Classical.choose h
protected def Nat.triple (n : Nat) : Nat := double n + n
section
variable (k : Nat)
private def hiddenSum (n : Nat) : Nat := n + k
theorem usesHidden (n : Nat) : hiddenSum k n = n + k := by grind [hiddenSum]
end
structure Pair where
  fst : Nat
  snd : Nat
  le : fst ≤ snd
def Pair.widen (p : Pair) : Pair where
  fst := p.fst
  snd := p.snd + 1
  le := by have := p.le; omega
-- The same last name does not make it recursive.
abbrev Outer.widen (p : Pair) : Pair := p.widen.widen
-- Lean elaborates these again.
def count : List Nat → Nat
  | [] => 0
  | _ :: xs => count xs + 1
def halves (n : Nat) : Nat := if h : n < 2 then 0 else halves (n - 2) + 1
decreasing_by omega
theorem usesDouble (n : Nat) : double n = 2 * n := by grind [double]
theorem usesEven (n : Nat) : Even (double n) := by exact ⟨n, by grind⟩
theorem usesSmall : (small 3 (by omega)).val = 3 := by grind [small]
theorem usesWiden (p : Pair) : p.widen.snd = p.snd + 1 := by grind [Pair.widen]
theorem usesCount (x : Nat) : count [x] = 1 := by grind [count]
