/-!
Corpus of the differential test for the 37 built-in constants.

`bench/differential/corpus.py` appends this file to `reference/Bundle.lean` and exports every
declaration of the namespace `Primitives` as one proof bundle. The exporter refuses a declaration
that depends on anything but the built-in constants, so this file has no structures, no `match`,
no digits (`OfNat`), no `Decidable` and no axioms. Recursors are applied directly.

A proof is irrelevant: `h = h'` holds without any reduction when both prove one proposition. So a
theorem that must force a reduction of `Or.rec`, `Exists.rec`, `And.left` or `Iff.mp` puts that
proof under `And.rec` with a motive in `Type`, which computes only when its major premise reduces
to `And.intro`.

Declarations on whose bundles Löb and Lean differ are in `Primitives.KnownGaps` at the end.
-/

set_option autoImplicit false

-- Several declarations have levels only in `max` or `imax`. That is their purpose.
set_option linter.checkUnivs false

/-- Closes `a = b` with `Eq.refl a` and leaves the comparison to the kernel. The elaborator does not
reduce proofs, so it refuses some equations that the kernel accepts. -/
elab "kernel_rfl" : tactic => Lean.Elab.Tactic.liftMetaTactic fun goal => do
  let some (_, a, _) := (← goal.getType).eq? | throwError "kernel_rfl: the goal is not an equation"
  goal.assign (← Lean.Meta.mkEqRefl a)
  return []

/-- The level as written. Lean's own elaborator already replaces `imax u 0` by `0`, `imax u u` by `u`
and `imax u (v + 1)` by `max u (v + 1)`, and the kernel would never see them. -/
partial def rawLevel (stx : Lean.Syntax) : Lean.Elab.Term.TermElabM Lean.Level := do
  match stx with
  | `(level| ($l)) => rawLevel l
  | `(level| $n:num) => return Lean.Level.ofNat n.getNat
  | `(level| $u:ident) => return .param u.getId
  | `(level| $l + $n:num) => return (← rawLevel l).addOffset n.getNat
  | `(level| max $a $b) => return .max (← rawLevel a) (← rawLevel b)
  | `(level| imax $a $b) => return .imax (← rawLevel a) (← rawLevel b)
  | _ => Lean.Elab.throwUnsupportedSyntax

elab "raw_sort% " l:level:max : term => return .sort (← rawLevel l)

noncomputable section

namespace Primitives

/-! ## Universe polymorphism

Parameters are declared in an order that is not alphabetical where the name says `Unsorted`. -/

def idS.{u} (α : Sort u) (a : α) : α := a

def constS.{u, v} (α : Sort u) (β : Sort v) (a : α) (_ : β) : α := a

def compS.{u, v, w} (α : Sort u) (β : Sort v) (γ : Sort w) (g : β → γ) (f : α → β) (a : α) : γ := g (f a)

def constUnsorted.{v, u} (α : Sort u) (β : Sort v) (a : α) (_ : β) : α := a

def compUnsorted.{w, u, v} (α : Sort u) (β : Sort v) (γ : Sort w) (g : β → γ) (f : α → β) (a : α) : γ :=
  g (f a)

/-- As strings `u_1 < u_10 < u_2`, which is neither the declared nor the numeric order. -/
def flipUnsorted.{u_2, u_10, u_1} (α : Sort u_1) (β : Sort u_2) (γ : Sort u_10) (f : α → β → γ)
    (b : β) (a : α) : γ := f a b

def Arrow.{u, v} (α : Sort u) (β : Sort v) : Sort (imax u v) := α → β

def ArrowUnsorted.{v, u} (α : Sort u) (β : Sort v) : Sort (imax u v) := α → β

def Pi.{u, v} (α : Sort u) (β : α → Sort v) : Sort (imax u v) := (a : α) → β a

def ArrowType.{u, v} (α : Type u) (β : Type v) : Type (max u v) := α → β

def Arrow3.{u, v, w} (α : Sort u) (β : Sort v) (γ : Sort w) : Sort (imax u (imax v w)) := α → β → γ

/-- The nested arrow unfolds to the same function type as `Arrow3`. -/
def arrow3Nested.{u, v, w} (α : Sort u) (β : Sort v) (γ : Sort w)
    (f : Arrow3.{u, v, w} α β γ) : Arrow.{u, imax v w} α (Arrow.{v, w} β γ) := f

def TypeOfSort.{u} : Type (u + 1) := Type u

def SortFamily.{u, v} (α : Sort u) : Sort (max u (v + 2)) := α → Type v

def idMax.{u, v} (α : Sort (max u v)) (a : α) : α := idS.{max u v} α a

def idIMax.{u, v} (α : Sort (imax u v)) (a : α) : α := idS.{imax u v} α a

/-- `idS` at a proposition, a type, a sort and a function type. -/
theorem idSLevels.{u, v} (p : Prop) (h : p) (α : Sort u) (β : Sort v) (f : α → β) :
    idS.{0} p h = h ∧ idS.{1} Nat Nat.zero = Nat.zero ∧ idS.{u + 1} (Sort u) α = α ∧ idS.{imax u v} (α → β) f = f :=
  ⟨rfl, rfl, rfl, rfl⟩

theorem constSLevels.{u, v} (α : Sort u) (β : Sort v) (f : α → β) (p : Prop) (h : p) :
    constS.{imax u v, 0} (α → β) p f h = f ∧ constS.{0, imax u v} p (α → β) h f = h ∧
      constS.{1, 2} Nat Type Nat.zero Bool = Nat.zero := ⟨rfl, rfl, rfl⟩

theorem constUnsortedLevels.{u, v} (α : Type u) (β : Sort v) (a : α) (b : β) :
    constUnsorted.{v, u + 1} α β a b = a ∧ constUnsorted.{u + 1, v} β α b a = b ∧
      constUnsorted.{0, 1} Nat True Nat.zero True.intro = Nat.zero := ⟨rfl, rfl, rfl⟩

theorem compSLevels.{u, v} (α : Sort u) (β : Sort v) (f : α → β) (a : α) :
    compS.{u, v, v} α β β (idS.{v} β) f a = f a ∧
      compS.{1, 1, 2} Nat Bool Type (fun _ => Nat) (fun _ => Bool.true) Nat.zero = Nat := ⟨rfl, rfl⟩

theorem compUnsortedLevels.{u, v, w} (α : Sort u) (β : Sort v) (γ : Sort w) (g : β → γ) (f : α → β) :
    compUnsorted.{w, u, v} α β γ g f = compS.{u, v, w} α β γ g f ∧
      compUnsorted.{imax u w, 1, imax u v} Nat (α → β) (α → γ) (compS.{u, v, w} α β γ g) (fun _ => f) Nat.zero
        = fun a => g (f a) := ⟨rfl, rfl⟩

theorem flipUnsortedLevels.{u, v} (α : Sort u) (β : Sort v) (a : α) (b : β) :
    flipUnsorted.{v, u, u} α β α (constS.{u, v} α β) b a = a ∧
      flipUnsorted.{1, 2, 1} Nat Bool Type (fun _ _ => Nat) Bool.true Nat.zero = Nat := ⟨rfl, rfl⟩

theorem arrowLevels.{u, v} (α : Sort u) (β : Sort v) (p q : Prop) :
    Arrow.{u, v} α β = (α → β) ∧ Arrow.{0, 0} p q = (p → q) ∧ Arrow.{v, u} β α = (β → α) ∧
      Arrow.{imax u v, 0} (α → β) p = ((α → β) → p) := ⟨rfl, rfl, rfl, rfl⟩

theorem arrowUnsortedLevels.{u, v} (α : Sort u) (β : Sort v) (p : Prop) :
    ArrowUnsorted.{v, u} α β = Arrow.{u, v} α β ∧ ArrowUnsorted.{u, v} β α = Arrow.{v, u} β α ∧
      ArrowUnsorted.{0, u} α p = (α → p) := ⟨rfl, rfl, rfl⟩

theorem piLevels.{u, v} (α : Sort u) (β : α → Sort v) (p : α → Prop) :
    Pi.{u, v} α β = ((a : α) → β a) ∧ Pi.{u, 0} α p = (∀ a, p a) ∧
      Pi.{u, v + 1} α (fun _ => Sort v) = (α → Sort v) := ⟨rfl, rfl, rfl⟩

theorem arrowTypeLevels.{u, v} (α : Type u) (β : Type v) :
    ArrowType.{u, v} α β = (α → β) ∧ ArrowType.{max u v, 0} (α → β) Nat = ((α → β) → Nat) ∧
      ArrowType.{0, u + 1} Nat (Type u) = (Nat → Type u) := ⟨rfl, rfl, rfl⟩

/-- `imax u 0` is `0`: a function into a proposition is a proposition, so its proofs are equal. -/
theorem impredicative.{u} (α : Sort u) (p : α → Prop) (f g : (a : α) → p a) : f = g := rfl

/-! Each declaration here makes the kernel compare the two levels of its type. -/

def maxComm.{u, v} (α : raw_sort% (max u v)) : raw_sort% (max v u) := α

def maxAssoc.{u, v, w} (α : raw_sort% (max (max u v) w)) : raw_sort% (max u (max v w)) := α

def maxAbsorb.{u, v} (α : raw_sort% (max u (max u v))) : raw_sort% (max v u) := α

def maxSelf.{u} (α : raw_sort% (max u u)) : Sort u := α

def maxZero.{u} (α : raw_sort% (max u 0)) : raw_sort% (max 0 u) := α

/-- `1` is below `u + 1`, so it drops out. -/
def maxSubsumed.{u, v} (α : raw_sort% (max 1 (max v (u + 1)))) : raw_sort% (max (u + 1) v) := α

/-- `2` is not below `u + 1`, so it stays. -/
def maxExplicit.{u} (α : raw_sort% (max (u + 1) 2)) : raw_sort% (max 1 (max 2 (u + 1))) := α

def maxOffsets.{u} (α : raw_sort% (max u (u + 2))) : raw_sort% (max (u + 1) (u + 2)) := α

def succMax.{u, v} (α : raw_sort% ((max u v) + 1)) : raw_sort% (max (u + 1) (v + 1)) := α

def imaxSelf.{u} (α : raw_sort% (imax u u)) : Sort u := α

def imaxFromZero.{u} (α : raw_sort% (imax 0 u)) : Sort u := α

def imaxZero.{u} (_ : Sort u) (α : raw_sort% (imax u 0)) : Prop := α

/-- `imax` never becomes `max` when its right side is a parameter, also under `max` and `+ 1`. -/
def imaxInMax.{u, v} (α : raw_sort% (max v ((imax u v) + 1))) : raw_sort% (max ((imax u v) + 1) v) := α

/-- `normalize` sorts below `imax`. -/
def imaxOfMax.{u, v, w} (α : raw_sort% (imax (max v u) (max w v))) : raw_sort% (imax (max u v) (max v w)) := α

/-- Lean's kernel proves this because `u` comes before `v` by name. `normalize` sorts the arguments
of `max`, but it does not sort the `max` that `mk_imax` returns. With the names exchanged Lean
rejects it. -/
def imaxSuccSorted.{u, v} (α : raw_sort% (max u (v + 1))) : raw_sort% (imax u (v + 1)) := α

/-! ## Eq -/

theorem eqRefl.{u} (α : Sort u) (a : α) : @Eq.{u} α a a := @Eq.refl.{u} α a

theorem eqProp (p : Prop) (h k : p) : @Eq.{0} p h k := @Eq.refl.{0} p h

theorem eqFunction.{u, v} (α : Sort u) (β : Sort v) (f : α → β) : @Eq.{imax u v} (α → β) f f :=
  @Eq.refl.{imax u v} (α → β) f

theorem eqMax.{u, v} (α : Sort (max u v)) (a : α) : @Eq.{max u v} α a a := @Eq.refl.{max u v} α a

def castS.{u} (α β : Sort u) (h : α = β) (a : α) : β := @Eq.rec.{u, u + 1} (Sort u) α (fun X _ => X) a β h

theorem castSRefl.{u} (α : Sort u) (a : α) : castS.{u} α α (Eq.refl α) a = a := rfl

/-- The K rule: `h` is a variable, and the motive is a type. -/
theorem castSK.{u} (α : Sort u) (h : α = α) (a : α) : castS.{u} α α h a = a := Eq.refl a

/-- `castS` at a type, at a proposition and at a function type. -/
theorem castSLevels.{u, v} (α : Sort u) (β : Sort v) (h : (α → β) = (α → β)) (f : α → β) (p : Prop) (hp : p)
    (hn : Nat = Nat) : castS.{imax u v} (α → β) (α → β) h f = f ∧ castS.{0} p p rfl hp = hp ∧
      castS.{1} Nat Nat hn Nat.zero = Nat.zero := ⟨rfl, rfl, rfl⟩

def transport.{u, v} (α : Sort u) (P : α → Sort v) (a b : α) (h : a = b) (x : P a) : P b :=
  @Eq.rec.{v, u} α a (fun c _ => P c) x b h

theorem transportK.{u, v} (α : Sort u) (P : α → Sort v) (a : α) (h : a = a) (x : P a) :
    transport.{u, v} α P a a h x = x := rfl

theorem transportConst.{u, v} (α : Sort u) (β : Sort v) (a : α) (x : β) :
    transport.{u, v} α (fun _ => β) a a rfl x = x := rfl

/-- The dependent eliminator, whose motive mentions the proof. -/
def eqJ.{u, v} (α : Sort u) (a : α) (P : (b : α) → a = b → Sort v) (x : P a rfl) (b : α) (h : a = b) : P b h :=
  @Eq.rec.{v, u} α a P x b h

/-- K, and `P a h` is `P a rfl` by proof irrelevance. -/
theorem eqJK.{u, v} (α : Sort u) (a : α) (P : (b : α) → a = b → Sort v) (x : P a rfl) (h : a = a) :
    eqJ.{u, v} α a P x a h = x := rfl

theorem eqSymm.{u} (α : Sort u) (a b : α) (h : a = b) : b = a :=
  @Eq.rec.{0, u} α a (fun c _ => c = a) (Eq.refl a) b h

theorem eqTrans.{u} (α : Sort u) (a b c : α) (h : a = b) (k : b = c) : a = c :=
  @Eq.rec.{0, u} α b (fun d _ => a = d) h c k

theorem eqCongr.{u, v} (α : Sort u) (β : Sort v) (f : α → β) (a b : α) (h : a = b) : f a = f b :=
  @Eq.rec.{0, u} α a (fun c _ => f a = f c) (Eq.refl (f a)) b h

theorem eqCongrFun.{u, v} (α : Sort u) (β : α → Sort v) (f g : (a : α) → β a) (h : f = g) (a : α) : f a = g a :=
  @Eq.rec.{0, imax u v} ((a : α) → β a) f (fun k _ => f a = k a) (Eq.refl (f a)) g h

/-- Two transports in a row; both compute by K. -/
theorem transportTwice.{u, v} (α : Sort u) (P : α → Sort v) (a : α) (h k : a = a) (x : P a) :
    transport.{u, v} α P a a h (transport.{u, v} α P a a k x) = x := rfl

/-- The result of the recursor is a function that is applied to one more argument. -/
theorem eqRecApplied.{u, v} (α : Sort u) (β : Sort v) (h : α = α) (f : α → β) (a : α) :
    @Eq.rec.{imax u v, u + 1} (Sort u) α (fun X _ => X → β) f α h a = f a := rfl

/-! ## And, Iff -/

def andElim.{u} (p q : Prop) (C : Sort u) (f : p → q → C) (h : p ∧ q) : C :=
  @And.rec.{u} p q (fun _ => C) f h

theorem andElimIntro.{u} (p q : Prop) (C : Sort u) (f : p → q → C) (hp : p) (hq : q) :
    andElim.{u} p q C f (And.intro hp hq) = f hp hq := rfl

def andElimDep.{u} (p q : Prop) (C : p ∧ q → Sort u) (f : (hp : p) → (hq : q) → C ⟨hp, hq⟩) (h : p ∧ q) : C h :=
  @And.rec.{u} p q C f h

theorem andElimDepIntro.{u} (p q : Prop) (C : p ∧ q → Sort u) (f : (hp : p) → (hq : q) → C ⟨hp, hq⟩)
    (hp : p) (hq : q) : andElimDep.{u} p q C f ⟨hp, hq⟩ = f hp hq := rfl

/-- `And.rec` into `Nat`, into `Type` and into a proposition. -/
theorem andElimLevels (p q : Prop) (hp : p) (hq : q) :
    andElim.{1} p q Nat (fun _ _ => Nat.zero) ⟨hp, hq⟩ = Nat.zero ∧
      andElim.{2} p q Type (fun _ _ => Bool) ⟨hp, hq⟩ = Bool ∧ andElim.{0} p q p (fun x _ => x) ⟨hp, hq⟩ = hp :=
  ⟨rfl, rfl, rfl⟩

theorem andNested.{u} (p q r : Prop) (C : Sort u) (f : p → q → r → C) (hp : p) (hq : q) (hr : r) :
    andElim.{u} (p ∧ q) r C (fun h hr => andElim.{u} p q C (fun hp hq => f hp hq hr) h) ⟨⟨hp, hq⟩, hr⟩ = f hp hq hr :=
  rfl

theorem andLeftReduces.{u} (p q r : Prop) (C : Sort u) (f : p → q → C) (hp : p) (hq : q) (hr : r) :
    andElim.{u} p q C f (And.left (And.intro (And.intro hp hq) hr)) = f hp hq := by kernel_rfl

theorem andRightReduces.{u} (p q r : Prop) (C : Sort u) (f : p → q → C) (hp : p) (hq : q) (hr : r) :
    andElim.{u} p q C f (And.right (And.intro hr (And.intro hp hq))) = f hp hq := by kernel_rfl

theorem andSwap (p q : Prop) (h : p ∧ q) : q ∧ p := And.intro (And.right h) (And.left h)

def iffElim.{u} (p q : Prop) (C : Sort u) (f : (p → q) → (q → p) → C) (h : p ↔ q) : C :=
  @Iff.rec.{u} p q (fun _ => C) f h

theorem iffElimIntro.{u} (p q : Prop) (C : Sort u) (f : (p → q) → (q → p) → C) (mp : p → q) (mpr : q → p) :
    iffElim.{u} p q C f (Iff.intro mp mpr) = f mp mpr := rfl

def iffElimDep.{u} (p q : Prop) (C : (p ↔ q) → Sort u) (f : (mp : p → q) → (mpr : q → p) → C ⟨mp, mpr⟩)
    (h : p ↔ q) : C h := @Iff.rec.{u} p q C f h

theorem iffElimLevels (p : Prop) (h : p → p) :
    iffElim.{1} p p Nat (fun _ _ => Nat.zero) ⟨h, h⟩ = Nat.zero ∧
      iffElim.{2} p p Type (fun _ _ => Nat) ⟨h, h⟩ = Nat ∧ iffElim.{0} p p (p → p) (fun mp _ => mp) ⟨h, h⟩ = h :=
  ⟨rfl, rfl, rfl⟩

theorem iffMpReduces.{u} (p q r : Prop) (C : Sort u) (f : p → q → C) (hr : r) (hp : p) (hq : q) :
    andElim.{u} p q C f (Iff.mp (Iff.intro (fun _ : r => And.intro hp hq) (fun _ => hr)) hr) = f hp hq := by kernel_rfl

theorem iffMprReduces.{u} (p q r : Prop) (C : Sort u) (f : p → q → C) (hr : r) (hp : p) (hq : q) :
    andElim.{u} p q C f (Iff.mpr (Iff.intro (fun _ => hr) (fun _ : r => And.intro hp hq)) hr) = f hp hq := by kernel_rfl

theorem iffSymm (p q : Prop) (h : p ↔ q) : q ↔ p := Iff.intro (Iff.mpr h) (Iff.mp h)

theorem iffTrans (p q r : Prop) (h : p ↔ q) (k : q ↔ r) : p ↔ r :=
  Iff.intro (fun hp => Iff.mp k (Iff.mp h hp)) (fun hr => Iff.mpr h (Iff.mpr k hr))

/-! ## True, False -/

def trueElim.{u} (C : Sort u) (x : C) (t : True) : C := @True.rec.{u} (fun _ => C) x t

theorem trueElimIntro.{u} (C : Sort u) (x : C) : trueElim.{u} C x True.intro = x := rfl

/-- `True` has the K rule too: `t` is a variable. -/
theorem trueElimK.{u} (C : Sort u) (x : C) (t : True) : trueElim.{u} C x t = x := rfl

def trueElimDep.{u} (C : True → Sort u) (x : C True.intro) (t : True) : C t := @True.rec.{u} C x t

theorem trueElimLevels.{u, v} (α : Sort u) (β : Sort v) (f : α → β) (t : True) (p : Prop) (h : p) :
    trueElim.{imax u v} (α → β) f t = f ∧ trueElim.{2} Type Nat t = Nat ∧ trueElim.{0} p h t = h :=
  ⟨rfl, rfl, rfl⟩

def falseElim.{u} (C : Sort u) (h : False) : C := @False.rec.{u} (fun _ => C) h

def falseElimDep.{u} (C : False → Sort u) (h : False) : C h := @False.rec.{u} C h

/-- `False.rec` has no rule. The two sides agree by proof irrelevance of its argument. -/
theorem falseElimIrrel.{u} (C : Sort u) (h k : False) : falseElim.{u} C h = falseElim.{u} C k := rfl

theorem falseElimLevels.{u, v} (α : Sort u) (β : Sort v) (h : False) (a : α) :
    falseElim.{imax u v} (α → β) h a = falseElim.{v} β h ∧ falseElim.{2} Type h = Nat ∧
      falseElim.{0} True h = trivial :=
  And.intro (falseElim.{0} _ h) (And.intro (falseElim.{0} _ h) rfl)

theorem notTrueIsFalse (h : ¬True) : False := h True.intro

/-! ## Or, Exists: elimination into propositions -/

theorem orElim (p q r : Prop) (f : p → r) (g : q → r) (h : p ∨ q) : r := @Or.rec p q (fun _ => r) f g h

theorem orSwap (p q : Prop) (h : p ∨ q) : q ∨ p := @Or.rec p q (fun _ => q ∨ p) Or.inr Or.inl h

theorem orAssoc (p q r : Prop) (h : (p ∨ q) ∨ r) : p ∨ (q ∨ r) :=
  @Or.rec (p ∨ q) r (fun _ => p ∨ (q ∨ r))
    (fun k => @Or.rec p q (fun _ => p ∨ (q ∨ r)) Or.inl (fun hq => Or.inr (Or.inl hq)) k)
    (fun hr => Or.inr (Or.inr hr)) h

/-- The motive depends on the proof. -/
theorem orDep (p q : Prop) (P : p ∨ q → Prop) (f : ∀ h, P (Or.inl h)) (g : ∀ h, P (Or.inr h)) (h : p ∨ q) : P h :=
  @Or.rec p q P f g h

theorem orInlReduces.{u} (p q r : Prop) (C : Sort u) (f : p → q → C) (hp : p) (hq : q) :
    andElim.{u} p q C f (@Or.rec p r (fun _ => p ∧ q) (fun h => ⟨h, hq⟩) (fun _ => ⟨hp, hq⟩) (Or.inl hp)) =
      f hp hq := rfl

theorem orInrReduces.{u} (p q r : Prop) (C : Sort u) (f : p → q → C) (hp : p) (hq : q) :
    andElim.{u} p q C f (@Or.rec r p (fun _ => p ∧ q) (fun _ => ⟨hp, hq⟩) (fun h => ⟨h, hq⟩) (Or.inr hp)) =
      f hp hq := rfl

theorem exIntro.{u} (α : Sort u) (a : α) : ∃ x : α, x = a := @Exists.intro.{u} α (fun x => x = a) a (Eq.refl a)

theorem exElim.{u} (α : Sort u) (P : α → Prop) (r : Prop) (f : ∀ a, P a → r) (h : ∃ a, P a) : r :=
  @Exists.rec.{u} α P (fun _ => r) f h

theorem exDep.{u} (α : Sort u) (P : α → Prop) (Q : (∃ a, P a) → Prop) (f : ∀ a h, Q ⟨a, h⟩) (h : ∃ a, P a) : Q h :=
  @Exists.rec.{u} α P Q f h

theorem exSwap.{u, v} (α : Sort u) (β : Sort v) (R : α → β → Prop) (h : ∃ a, ∃ b, R a b) : ∃ b, ∃ a, R a b :=
  @Exists.rec.{u} α (fun a => ∃ b, R a b) (fun _ => ∃ b, ∃ a, R a b)
    (fun a k => @Exists.rec.{v} β (R a) (fun _ => ∃ b, ∃ a, R a b) (fun b r => ⟨b, a, r⟩) k) h

theorem exReduces.{u, v} (α : Sort u) (a : α) (p q : Prop) (C : Sort v) (f : p → q → C) (hp : p) (hq : q) :
    andElim.{v} p q C f (@Exists.rec.{u} α (fun _ => p) (fun _ => p ∧ q) (fun _ h => ⟨h, hq⟩) ⟨a, hp⟩) = f hp hq := rfl

/-- `Exists` over a proposition, a type, a sort and a function type. -/
theorem exLevels.{u, v} (α : Sort u) (β : Sort v) (f : α → β) (p : Prop) (h : p) :
    (@Exists.{0} p fun _ => True) ∧ (@Exists.{1} Nat fun n => n = Nat.zero) ∧
      (@Exists.{u + 1} (Sort u) fun γ => γ = α) ∧ (@Exists.{imax u v} (α → β) fun g => g = f) :=
  ⟨exElim.{0} p (fun _ => True) _ (fun x t => ⟨x, t⟩) ⟨h, True.intro⟩, exIntro.{1} Nat Nat.zero,
    exIntro.{u + 1} (Sort u) α, exIntro.{imax u v} (α → β) f⟩

/-! ## Bool -/

def cond.{u} (C : Sort u) (f t : C) (b : Bool) : C := @Bool.rec.{u} (fun _ => C) f t b

theorem condLevels.{u, v} (α : Sort u) (β : Sort v) (f g : α → β) (p : Prop) (h k : p) :
    cond.{imax u v} (α → β) f g Bool.true = g ∧ cond.{2} Type Nat Bool Bool.false = Nat ∧
      cond.{0} p h k Bool.true = k :=
  ⟨rfl, rfl, rfl⟩

def boolNot (b : Bool) : Bool := cond.{1} Bool Bool.true Bool.false b

def boolAnd (a b : Bool) : Bool := cond.{1} Bool Bool.false b a

theorem boolNotNot (b : Bool) : boolNot (boolNot b) = b :=
  @Bool.rec.{0} (fun b => boolNot (boolNot b) = b) rfl rfl b

theorem boolAndComm (a b : Bool) : boolAnd a b = boolAnd b a :=
  @Bool.rec.{0} (fun a => boolAnd a b = boolAnd b a)
    (@Bool.rec.{0} (fun b => boolAnd Bool.false b = boolAnd b Bool.false) rfl rfl b)
    (@Bool.rec.{0} (fun b => boolAnd Bool.true b = boolAnd b Bool.true) rfl rfl b) a

/-- A type that computes from a value, and a term of that type. -/
def BoolFamily (b : Bool) : Type := @Bool.rec.{2} (fun _ => Type) Nat Bool b

def boolFamilyInhabitant (b : Bool) : BoolFamily b := @Bool.rec.{1} BoolFamily Nat.zero Bool.true b

theorem boolTrueNeFalse (h : Bool.true = Bool.false) : False :=
  transport.{1, 0} Bool (fun b => cond.{1} Prop False True b) Bool.true Bool.false h True.intro

/-! ## Nat -/

def one : Nat := Nat.succ Nat.zero
def two : Nat := Nat.succ one
def three : Nat := Nat.succ two

/-- Recursion on the second argument, as in Lean. -/
def add (m n : Nat) : Nat := @Nat.rec.{1} (fun _ => Nat) m (fun _ ih => Nat.succ ih) n

def mul (m n : Nat) : Nat := @Nat.rec.{1} (fun _ => Nat) Nat.zero (fun _ ih => add ih m) n

def fact (n : Nat) : Nat := @Nat.rec.{1} (fun _ => Nat) one (fun k ih => mul ih (Nat.succ k)) n

/-- Uses the predecessor and not the recursive call. -/
def pred (n : Nat) : Nat := @Nat.rec.{1} (fun _ => Nat) Nat.zero (fun k _ => k) n

theorem addComputes : add two three = Nat.succ (Nat.succ three) := rfl

theorem mulComputes : mul two three = add three three := rfl

theorem factComputes : fact three = mul two three := rfl

theorem predSucc (n : Nat) : pred (Nat.succ n) = n := rfl

/-- The recursive call on a variable stays, one constructor comes out. -/
theorem addSucc (m n : Nat) : add m (Nat.succ n) = Nat.succ (add m n) := rfl

theorem zeroAdd (n : Nat) : add Nat.zero n = n :=
  @Nat.rec.{0} (fun n => add Nat.zero n = n) rfl (fun k ih => eqCongr.{1, 1} Nat Nat Nat.succ (add Nat.zero k) k ih) n

theorem succAdd (m n : Nat) : add (Nat.succ m) n = Nat.succ (add m n) :=
  @Nat.rec.{0} (fun n => add (Nat.succ m) n = Nat.succ (add m n)) rfl
    (fun k ih => eqCongr.{1, 1} Nat Nat Nat.succ (add (Nat.succ m) k) (Nat.succ (add m k)) ih) n

theorem addComm (m n : Nat) : add m n = add n m :=
  @Nat.rec.{0} (fun n => add m n = add n m) (eqSymm.{1} Nat (add Nat.zero m) m (zeroAdd m))
    (fun k ih => eqTrans.{1} Nat (Nat.succ (add m k)) (Nat.succ (add k m)) (add (Nat.succ k) m)
      (eqCongr.{1, 1} Nat Nat Nat.succ (add m k) (add k m) ih)
      (eqSymm.{1} Nat (add (Nat.succ k) m) (Nat.succ (add k m)) (succAdd k m))) n

/-- A motive of functions, and a recursor inside the case of another one. -/
def ackermann (m : Nat) : Nat → Nat :=
  @Nat.rec.{1} (fun _ => Nat → Nat) Nat.succ
    (fun _ f n => @Nat.rec.{1} (fun _ => Nat) (f one) (fun _ ih => f ih) n) m

theorem ackermannComputes : ackermann two one = Nat.succ (add two two) := rfl

/-- `α → … → α → α` with `n` arguments: a recursor into a sort. -/
def NFun.{u} (α : Type u) (n : Nat) : Type u := @Nat.rec.{u + 2} (fun _ => Type u) α (fun _ T => α → T) n

/-- Type checking the cases needs `NFun` to compute. -/
def nConst.{u} (α : Type u) (a : α) (n : Nat) : NFun.{u} α n :=
  @Nat.rec.{u + 1} (fun n => NFun.{u} α n) a (fun _ f _ => f) n

theorem nFunLevels.{u} (α : Type u) (a b c : α) :
    nConst.{u} α a two b c = a ∧ nConst.{0} Nat one one Nat.zero = one ∧
      nConst.{u + 1} (Type u) α one α = α := ⟨rfl, rfl, rfl⟩

def iterate.{u} (α : Sort u) (f : α → α) (n : Nat) (a : α) : α := @Nat.rec.{u} (fun _ => α) a (fun _ ih => f ih) n

theorem iterateLevels.{u, v} (α : Sort u) (β : Sort v) (f : (α → β) → α → β) (g : α → β) :
    iterate.{imax u v} (α → β) f two g = f (f g) ∧ iterate.{1} Nat Nat.succ three Nat.zero = three ∧
      iterate.{1} Prop (fun p => p → True) one False = (False → True) := ⟨rfl, rfl, rfl⟩

theorem zeroNeSucc (n : Nat) (h : Nat.zero = Nat.succ n) : False :=
  transport.{1, 0} Nat (fun k => @Nat.rec.{1} (fun _ => Prop) True (fun _ _ => False) k) Nat.zero
    (Nat.succ n) h True.intro

theorem succInj (m n : Nat) (h : Nat.succ m = Nat.succ n) : m = n :=
  eqCongr.{1, 1} Nat Nat pred (Nat.succ m) (Nat.succ n) h

/-- K with endpoints that are equal only after computation. -/
theorem castComputedK.{v} (P : Nat → Sort v) (h : add one one = two) (x : P (add one one)) :
    transport.{1, v} Nat P (add one one) two h x = x := rfl

/-! ## List -/

def append.{u} (α : Type u) (xs ys : List.{u} α) : List.{u} α :=
  @List.rec.{u + 1, u} α (fun _ => List.{u} α) ys (fun x _ ih => List.cons x ih) xs

def map.{u, v} (α : Type u) (β : Type v) (f : α → β) (xs : List.{u} α) : List.{v} β :=
  @List.rec.{v + 1, u} α (fun _ => List.{v} β) List.nil (fun x _ ih => List.cons (f x) ih) xs

/-- Declared with the level of the result first. -/
def foldrUnsorted.{v, u} (α : Type u) (β : Sort v) (f : α → β → β) (b : β) (xs : List.{u} α) : β :=
  @List.rec.{v, u} α (fun _ => β) b (fun x _ ih => f x ih) xs

def length.{u} (α : Type u) (xs : List.{u} α) : Nat := foldrUnsorted.{1, u} α Nat (fun _ n => Nat.succ n) Nat.zero xs

def reverse.{u} (α : Type u) (xs : List.{u} α) : List.{u} α :=
  @List.rec.{u + 1, u} α (fun _ => List.{u} α) List.nil (fun x _ ih => append.{u} α ih (List.cons x List.nil)) xs

def join.{u} (α : Type u) (xss : List.{u} (List.{u} α)) : List.{u} α :=
  foldrUnsorted.{u + 1, u} (List.{u} α) (List.{u} α) (append.{u} α) List.nil xss

/-- `List.{max u v}` of functions. -/
def applyAll.{u, v} (α : Type u) (β : Type v) (fs : List.{max u v} (α → β)) (a : α) : List.{v} β :=
  map.{max u v, v} (α → β) β (fun f => f a) fs

/-- A proposition by recursion over a list. -/
def All.{u} (α : Type u) (P : α → Prop) (xs : List.{u} α) : Prop :=
  @List.rec.{1, u} α (fun _ => Prop) True (fun x _ ih => P x ∧ ih) xs

theorem appendCons.{u} (α : Type u) (x : α) (xs ys : List.{u} α) :
    append.{u} α (List.cons x xs) ys = List.cons x (append.{u} α xs ys) := rfl

theorem appendNil.{u} (α : Type u) (xs : List.{u} α) : append.{u} α xs List.nil = xs :=
  @List.rec.{0, u} α (fun xs => append.{u} α xs List.nil = xs) rfl
    (fun x xs ih => eqCongr.{u + 1, u + 1} (List.{u} α) (List.{u} α) (List.cons x) (append.{u} α xs List.nil) xs ih) xs

theorem appendAssoc.{u} (α : Type u) (xs ys zs : List.{u} α) :
    append.{u} α (append.{u} α xs ys) zs = append.{u} α xs (append.{u} α ys zs) :=
  @List.rec.{0, u} α (fun xs => append.{u} α (append.{u} α xs ys) zs = append.{u} α xs (append.{u} α ys zs)) rfl
    (fun x xs ih => eqCongr.{u + 1, u + 1} (List.{u} α) (List.{u} α) (List.cons x)
      (append.{u} α (append.{u} α xs ys) zs) (append.{u} α xs (append.{u} α ys zs)) ih) xs

theorem mapMap.{u, v, w} (α : Type u) (β : Type v) (γ : Type w) (g : β → γ) (f : α → β) (xs : List.{u} α) :
    map.{v, w} β γ g (map.{u, v} α β f xs) = map.{u, w} α γ (compS.{u + 1, v + 1, w + 1} α β γ g f) xs :=
  @List.rec.{0, u} α
    (fun xs => map.{v, w} β γ g (map.{u, v} α β f xs) = map.{u, w} α γ (compS.{u + 1, v + 1, w + 1} α β γ g f) xs) rfl
    (fun x xs ih => eqCongr.{w + 1, w + 1} (List.{w} γ) (List.{w} γ) (List.cons (g (f x)))
      (map.{v, w} β γ g (map.{u, v} α β f xs)) (map.{u, w} α γ (compS.{u + 1, v + 1, w + 1} α β γ g f) xs) ih) xs

theorem reverseComputes.{u} (α : Type u) (a b c : α) :
    reverse.{u} α (List.cons a (List.cons b (List.cons c List.nil))) =
      List.cons c (List.cons b (List.cons a List.nil)) :=
  rfl

theorem joinComputes.{u} (α : Type u) (a b c : α) :
    join.{u} α (List.cons (List.cons a List.nil) (List.cons (List.cons b (List.cons c List.nil)) List.nil)) =
      List.cons a (List.cons b (List.cons c List.nil)) := rfl

/-- Lists of values, of types and of functions. -/
theorem lengthLevels.{u, v} (α : Type u) (β : Type v) (f : α → β) :
    length.{0} Nat (List.cons one List.nil) = one ∧ length.{u + 1} (Type u) (List.cons α (List.cons α List.nil)) = two ∧
      length.{max u v} (α → β) (List.cons f List.nil) = one := ⟨rfl, rfl, rfl⟩

theorem applyAllComputes.{u, v} (α : Type u) (β : Type v) (f g : α → β) (a : α) :
    applyAll.{u, v} α β (List.cons f (List.cons g List.nil)) a = List.cons (f a) (List.cons (g a) List.nil) := rfl

theorem foldrUnsortedLevels.{u, v} (α : Type u) (β : Type v) (a : α) (b : β) (f : α → β → β) :
    foldrUnsorted.{v + 1, u} α β f b (List.cons a List.nil) = f a b ∧
      foldrUnsorted.{u + 1, v} β α (fun _ x => x) a (List.cons b List.nil) = a ∧
        foldrUnsorted.{2, 0} Nat Type (fun _ T => Nat → T) Bool (List.cons one List.nil) = (Nat → Bool) :=
          ⟨rfl, rfl, rfl⟩

theorem allComputes (P : Nat → Prop) (h : P one) (k : P two) : All.{0} Nat P (List.cons one (List.cons two List.nil)) :=
  And.intro h (And.intro k True.intro)

theorem consNeNil.{u} (α : Type u) (x : α) (xs : List.{u} α) (h : List.cons x xs = List.nil) : False :=
  transport.{u + 1, 0} (List.{u} α) (fun l => @List.rec.{1, u} α (fun _ => Prop) False (fun _ _ _ => True) l)
    (List.cons x xs) List.nil h True.intro

/-- `List.rec` and `Nat.rec` in one computation. -/
def sum (xs : List.{0} Nat) : Nat := foldrUnsorted.{1, 0} Nat Nat add Nat.zero xs

theorem sumMapComputes : sum (map.{0, 0} Nat Nat (mul two) (List.cons one (List.cons two List.nil))) =
    mul two three := rfl

/-! ## Proof irrelevance, η, `let`, δ -/

theorem proofIrrel (p : Prop) (h k : p) : h = k := rfl

/-- `p` is a proposition only because `imax u 0` is `0`. -/
theorem proofIrrelIMaxZero.{u} (_ : Sort u) (p : raw_sort% (imax u 0)) (h k : p) : @Eq.{0} p h k :=
  @Eq.refl.{0} p h

/-- `Arrow` returns `Sort (imax u v)`, which is `Prop` here only after instantiation. -/
theorem proofIrrelArrow.{u} (α : Sort u) (p : Prop) (f g : Arrow.{u, 0} α p) : f = g := rfl

/-- Two proofs inside the argument of a family. -/
def proofIrrelFamily.{u} (p : Prop) (C : p → Sort u) (h k : p) (x : C h) : C k := x

theorem etaFunction.{u, v} (α : Sort u) (β : Sort v) (f : α → β) : (fun x => f x) = f := rfl

theorem etaDependent.{u, v} (α : Sort u) (β : α → Sort v) (f : (a : α) → β a) : f = fun x => f x := rfl

theorem etaTwice.{u, v, w} (α : Sort u) (β : Sort v) (γ : Sort w) (f : α → β → γ) : (fun x y => f x y) = f := rfl

theorem etaConstructor : (fun n => Nat.succ n) = Nat.succ := rfl

/-- η on a recursor without its major premise. -/
theorem etaRecursor (m : Nat) : (fun n => add m n) = @Nat.rec.{1} (fun _ => Nat) m (fun _ ih => Nat.succ ih) := rfl

/-- The body has its type only because `A` is `Nat`. -/
def letType : Nat := let A : Type := Nat; let f : A → Nat := fun x => x; f Nat.zero

theorem letComputes : letType = Nat.zero := rfl

def letPolymorphic.{u} (α : Sort u) (a : α) : α := let β : Sort u := α; let b : β := a; b

theorem letInStatement : let n : Nat := two; add n one = three := rfl

def ZeroPred : Nat → Prop := fun n => n = Nat.zero

/-- The statement is an equation only after `ZeroPred` unfolds. -/
theorem definitionUnfolds : ZeroPred (pred one) := Eq.refl Nat.zero

theorem lemmaLeft : True ∧ True := And.intro True.intro True.intro

theorem lemmaRight : True ∧ True := andSwap True True lemmaLeft

/-- Two theorems are equal by proof irrelevance; neither has to unfold. -/
theorem theoremStaysFolded.{u} (C : True ∧ True → Sort u) (x : C lemmaLeft) : @Eq.{u} (C lemmaRight) x x := rfl

/-! ## Known gaps

Lean accepts every declaration here. At commit 71dc46f the two checkers disagree on the bundles of
all but `trueAndTrue` and `trueIffTrue`, which the theorems after them use. Without `--known-gaps`,
corpus.py leaves this section out. When a gap closes, move its declarations up. -/

namespace KnownGaps

/-! Cause (#9): `mk_imax` in level.cpp returns `u` for `imax 1 u`. `imax` in kernel/levels.blood
does this for `imax 0 u` only, so Löb rejects with `TypeMismatch`. -/

def imaxOne.{u} (α : raw_sort% (imax 1 u)) : Sort u := α

/-- The type of a function from a type to `Sort u` is in `Sort (imax 1 u)`. -/
def Sequence.{u} (α : Sort u) : Sort u := Nat → α

theorem sequenceLevels.{u} (α : Sort u) (p : Prop) :
    Sequence.{u} α = (Nat → α) ∧ Sequence.{0} p = (Nat → p) ∧ Sequence.{u + 1} (Sort u) = (Nat → Sort u) :=
  ⟨rfl, rfl, rfl⟩

def imaxOneNested.{u, v} (α : raw_sort% (imax u (imax 1 v))) : raw_sort% (imax u v) := α

/-! Cause: `is_delta` in type_checker.cpp unfolds theorems too (`has_value` in declaration.h).
`Kernel.define` in kernel/check.blood stores no value for a theorem, so a recursor whose major
premise is a theorem does not compute, and Löb rejects with `TypeMismatch`. -/

theorem trueAndTrue : True ∧ True := And.intro True.intro True.intro

theorem andRecOnTheorem : andElim.{1} True True Nat (fun _ _ => one) trueAndTrue = one := by kernel_rfl

theorem trueIffTrue : True ↔ True := Iff.intro (fun h => h) (fun h => h)

theorem iffRecOnTheorem : iffElim.{1} True True Nat (fun _ _ => one) trueIffTrue = one := by kernel_rfl

/-! Cause (#9): the exporter numbers universe parameters in the order of the declaration, not of the
names. Lean's kernel accepts the declaration because `a` comes before `b`, and it rejects the bundle,
in which `a` is `param 1`. Löb accepts the bundle because it compares levels by their values. -/

def imaxSuccUnsorted.{b, a} (α : raw_sort% (max a (b + 1))) : raw_sort% (imax a (b + 1)) := α

/-! Cause: Replay.lean calls `param N` `uN`, and Lean compares names as strings, so `u10` comes
before `u2`. From 11 universe parameters on, the bundle that Lean replays has another order than
the declaration. Lean accepts the declaration because `c` comes before `k`, and it rejects the
replayed bundle. Löb accepts the bundle. -/

def imaxSuccElevenParams.{a, b, c, d, e, f, g, h, i, j, k}
    (_ : raw_sort% (max a (max b (max d (max e (max f (max g (max h (max i j)))))))))
    (α : raw_sort% (max c (k + 1))) : raw_sort% (imax c (k + 1)) := α

end KnownGaps

end Primitives
