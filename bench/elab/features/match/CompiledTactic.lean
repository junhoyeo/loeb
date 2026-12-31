-- lean: accept
theorem probe : ∀ n : Nat, n = 0 ∨ 0 < n | 0 => by omega | n + 1 => by omega
