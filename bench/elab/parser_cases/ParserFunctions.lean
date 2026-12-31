import Mathlib.Data.Finsupp.Notation
import Mathlib.Tactic.CrossRefAttribute
import Batteries.Util.ProofWanted
example : ℕ →₀ ℕ := fun₀ | 1 => 2
example (f : (ℕ →₀ ℕ) → ℕ) (k : ℕ × ℕ) : f (fun₀ | 0 => k.1 | 1 => k.2) = 3 := sorry
example : ℕ →₀ ℕ := fun₀
  | 1 | 2 => 3
  | 4 => 5
#check_failure `(fun₀ | $x => $y)
@[simp, dlmf 4.14.E1] theorem a1 : 1 = 1 := rfl
@[dlmf 18.5.E1_5 "text"] theorem a2 : 1 = 1 := rfl
@[lmfdb ec.q_curve "c"] theorem a3 : 1 = 1 := rfl
@[pibase topology P000001] theorem a4 : 1 = 1 := rfl
@[stacks 04VC, wikidata Q42] theorem a5 : 1 = 1 := rfl
proof_wanted b1 (n : ℕ) : n = n
def_wanted b2 : ℕ → ℕ
