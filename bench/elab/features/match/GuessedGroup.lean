-- lean: accept
/-! Termination measures that Lean finds for mutual functions. -/
namespace GuessedGroup

mutual
def evenSteps (n : Nat) (acc : List Nat) : List Nat :=
  if h : n = 0 then acc else oddSteps (n / 2) (n :: acc)
def oddSteps (n : Nat) (acc : List Nat) : List Nat :=
  if h : n = 0 then acc else evenSteps (n - 1) acc
end

/- One function calls the other with the same argument. -/
mutual
def outer (n : Nat) : Nat := if h : n = 0 then 0 else inner n + 1
def inner (n : Nat) : Nat := if h : n ≤ 1 then 0 else outer (n / 2)
end

/- Different positions, and a bound that grows. -/
mutual
def climb (limit i : Nat) (xs : List Nat) : Nat :=
  if h : i < limit then fall (i + 1) limit + 1 else xs.length
def fall (i limit : Nat) : Nat :=
  if h : i < limit then climb limit (i + 1) [] else 0
end

mutual
def sizeA {α : Type} (x : α) (l : List α) (n : Nat) : Nat :=
  match l, n with
  | [], _ => 0
  | _ :: l, n => sizeB x (n + 1) l
def sizeB {α : Type} (x : α) (n : Nat) (l : List α) : Nat :=
  match n with
  | 0 => l.length
  | n + 1 => if n = 3 then sizeA x l 7 else sizeB x n l
end

mutual
theorem outer_le (n : Nat) : outer n ≤ n + 1 := by
  unfold outer; split
  · omega
  · have := inner_le n; omega
theorem inner_le (n : Nat) : inner n ≤ n := by
  unfold inner; split
  · omega
  · have := outer_le (n / 2); omega
end

def many (a1 a2 a3 a4 a5 a6 a7 a8 a9 a10 a11 a12 a13 a14 a15 a16 a17 a18 a19 a20 a21 a22 a23 a24 a25 a26 a27 a28 a29 a30 a31 a32 a33 n : Nat) : Nat :=
  if h : n = 0 then a1 else many a2 a1 a3 a4 a5 a6 a7 a8 a9 a10 a11 a12 a13 a14 a15 a16 a17 a18 a19 a20 a21 a22 a23 a24 a25 a26 a27 a28 a29 a30 a31 a32 a33 (n / 2)
end GuessedGroup
