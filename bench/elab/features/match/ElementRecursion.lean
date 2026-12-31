-- lean: accept

-- The preprocessing of well-founded recursion attaches `t ∈ ts` to the elements of `ts`.
inductive T | node : Nat → List T → T
theorem lt (n : Nat) (ts : List T) (t : T) (h : t ∈ ts) : sizeOf t < sizeOf (T.node n ts) := by
  have := List.sizeOf_lt_of_mem h
  simp only [T.node.sizeOf_spec]
  exact Nat.lt_of_lt_of_le this (Nat.le_add_left _ _)
def T.sum : T → Nat
  | .node n ts => n + (ts.map fun t => t.sum).sum
termination_by t => t
decreasing_by exact lt _ _ _ (by assumption)
def T.size (t : T) : Nat :=
  match t with
  | .node _ ts => 1 + (ts.foldl (fun acc t => acc + t.size) 0)
termination_by sizeOf t
decreasing_by exact lt _ _ _ (by assumption)
def T.copy : T → T
  | .node n ts => .node n (ts.map T.copy)
termination_by t => t
decreasing_by exact lt _ _ _ (by assumption)
def T.deep : T → List Nat
  | .node n ts => n :: ((ts.reverse.filter fun _ => true).flatMap fun t => t.deep)
termination_by t => t
decreasing_by exact lt _ _ _ (by assumption)
def T.withLet : T → Nat
  | .node n ts =>
    let k := n + 1
    let us := ts
    k + (us.map fun t => t.withLet).sum
termination_by t => t
decreasing_by exact lt _ _ _ (by assumption)
/-- The conditional inside keeps the proof `h` as it is: the preprocessing uses no `@[congr]` theorem. -/
def below (n i e : Nat) : Nat :=
  if h : i < n then
    let k := (⟨i, h⟩ : Fin n)
    if k.val = 3 then below n (i + 1) e else e
  else e
termination_by n - i
decreasing_by exact Nat.sub_succ_lt_self _ _ h
