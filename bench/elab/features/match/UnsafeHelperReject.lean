-- lean: reject
unsafe def count (n : Nat) : Nat := go n
where go (i : Nat) : Nat := go (i + 1)
theorem wrong : count.go 0 = count.go 0 := rfl
