-- lean: accept
theorem probe {a b : Nat} : b = a → a = b | e => by rw [← e]
