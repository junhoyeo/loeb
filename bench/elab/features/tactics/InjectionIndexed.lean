-- lean: accept
inductive V (α : Type u) : Nat → Type u where | nil : V α 0 | cons (x : α) (t : V α n) : V α (n+1)
inductive K : Bool → Type where | a : K true | b (n : Nat) : K false | c (n m : Nat) : K true
inductive W (α : Type u) : List α → Type u where | one (x : α) (n : Nat) : W α [x] | two (xs ys : List α) (w : W α xs) : W α (xs ++ ys)
inductive Q : Nat → Type where | mk (n : Nat) (h : 0 < n) (k : Fin n) : Q n
structure Poly (α : Sort u) where
  val : α
  num : Nat
theorem i1 (x y : α) (s t : V α n) (h : V.cons x s = V.cons y t) : x = y := by injection h
theorem i2 (x y : α) (s t : V α n) (h : V.cons x s = V.cons y t) : x = y ∧ s = t := by injection h with _ h1 h2; exact ⟨h1, h2⟩
theorem i3 (n m : Nat) (h : K.c n m = K.c 1 2) : n = 1 := by injection h
theorem i4 (n m : Nat) (h : K.a = K.c n m) : False := by injection h
theorem i5 (n m : Nat) (h : K.b n = K.b m) (g : n ≠ m) : False := by injection h; apply g; assumption
theorem i6 (h : K.a = K.a) : True := by injection h; trivial
theorem i7 (x y : α) (n m : Nat) (h : W.one x n = W.one x m) : n = m := by injection h
theorem i8 (a b : 0 < n) (k l : Fin n) (h : Q.mk n a k = Q.mk n b l) : k = l := by injection h
theorem i9 (x y : α) (s t : V α n) (h : HEq (V.cons x s) (V.cons y t)) : x = y := by injection h
theorem i10 (p : Prop) (a b : p) (n m : Nat) (h : Poly.mk a n = Poly.mk b m) : n = m := by injection h
theorem i11 (n m : Nat) (h : n + 2 = m + 2) : n + 1 = m + 1 := by injection h
theorem i12 (h : (3 : Nat) = 5) : False := by injection h with h; injection h with h; injection h with h; injection h
theorem i13 (x y : α) (s t : V α n) (h : V.cons x s = V.cons y t) (q : s ≠ t) : False := by injection h with a b c; exact q c
def i14 (x y : α) (s t : V α n) (h : V.cons x s = V.cons y t) (f : V α n → Nat) : { k : Nat // k = f s ∧ k = f t } := by injection h with a b c; exact ⟨f s, rfl, congrArg f c⟩
