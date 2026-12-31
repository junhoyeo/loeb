import Mathlib.Tactic.TermCongr
-- `congr(...)` fixes metavariables of its expected type. It needs Mathlib, as SetTerms.lean does.
theorem congr_e1 {f g : Nat → Nat} (h : f = g) (a : Nat) (ha : g 1 = a) : f 1 = a := Eq.trans congr($h _) ha
theorem congr_e2 {f g : Nat → Nat} (h : f = g) (a : Nat) (ha : g 1 = a) : f 1 = a := Eq.trans congr($h 1) ha
theorem congr_e3 {a b : Nat} (h : a = b) (f : Nat → Nat → Nat) (c : Nat) (hc : f b 2 = c) : f a 2 = c := Eq.trans congr(f $h 2) hc
theorem congr_e4 {a b : Nat} (h : a = b) (c : Nat → Nat) (hc : (fun x => x + b) = c) : (fun x => x + a) = c := Eq.trans congr(fun x => x + $h) hc
theorem congr_e5 {p q : Prop} (h : p ↔ q) (r : Prop) (hr : (q ∧ True) = r) : (p ∧ True) = r := Eq.trans congr($h ∧ True) hr
theorem congr_e6 {p q : Prop} (h : p ↔ q) (r : Prop) (hr : (q ∧ True) ↔ r) : (p ∧ True) ↔ r := Iff.trans congr($h ∧ True) hr
theorem congr_e7 {a b : Nat} (h : a = b) (r : Prop) (hr : (∀ x : Nat, x = b) = r) : (∀ x : Nat, x = a) = r := Eq.trans congr(∀ x : Nat, x = $h) hr
theorem congr_e8 {p q : Prop} (h : p ↔ q) (r : Prop) (hr : (q → q) = r) : (p → p) = r := Eq.trans congr($h → $h) hr
theorem congr_e9 (f : Nat → Nat) (h : ∀ n, f n = n) (c : Nat) (hc : 3 + 1 = c) : f 3 + 1 = c := Eq.trans congr($(h _) + 1) hc
theorem congr_k1 {f g : Nat → Nat → Nat} (h : f = g) {a b : Nat} (k : a = b) (c : Nat) (hc : g b b = c) : f a a = c := Eq.trans congr($h $k $k) hc
theorem congr_k2 {α : Type} {f g : α → Nat} (h : f = g) (x : α) (c : Nat) (hc : g x + g x = c) : f x + f x = c := Eq.trans congr($h x + $h x) hc
theorem congr_k3 (f : Nat → Nat → Nat) (h : ∀ m n, f m n = f n m) (c : Nat) (hc : f 2 1 = c) : f 1 2 = c := Eq.trans congr($(h _ _)) hc
