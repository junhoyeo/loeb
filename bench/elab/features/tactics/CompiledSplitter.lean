-- lean: accept

-- The number of `two._proof_2` counts the splitter that `split` makes only once.
def one (a b : Nat) (h : a ≤ b) : { f : Nat → Nat // ∀ n, a ≤ f n } :=
  ⟨fun n => match n with | 0 => a | _ => b, fun n => by grind⟩
def two (a b : Nat) (h : a ≤ b) : { f : Nat → Nat // ∀ n, a ≤ f n } :=
  ⟨fun n => match n with | 0 => a | _ => b, fun n => by dsimp only; split <;> omega⟩
