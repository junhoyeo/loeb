import Lean
open Lean
set_option linter.unusedVariables false
def f1 (xs : List (Nat × Nat)) : IO Nat := do
  let mut s := 0
  for (a, b) in xs do
    s := s + a * b
  return s
def f2 (xs : List Nat) (ys : Array (Nat × Nat)) : IO Nat := do
  let mut s := 0
  for x in xs, (y, _) in ys, z in [1,2,3] do
    s := s + x * y + z
  for _ in xs, y in ys do s := s + y.1
  return s
def f3 (o : Option Nat) (p : IO (Option Nat)) (b : Bool) : IO Nat := do
  if let some x := o then
    return x
  else if b then
    return 1
  else if let some y ← p then
    return y
  else if h : 1 < 2 then IO.println "a"
  if b then IO.println "x"
  if let some y ← p then IO.println s!"y {y}"
  if let some y := o then IO.println "z" else IO.println "w"
  if b then pure () else if !b then pure () else pure ()
  return 0
structure P where
  a : Nat
  b : Nat
def g (a : Nat) := { a, b := 2 : P }
def g2 := { a := 1, b := 2 : P }
def u (n : Nat) : Nat := if n = 0 then unreachable! else n
