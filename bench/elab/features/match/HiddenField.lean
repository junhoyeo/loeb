-- lean: accept
/-! `_` and a name for a field make two matchers when the parameters of a later constructor mention it. -/
namespace HiddenField
variable (p q : Nat → Prop)
def t1 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨_, x, y, z⟩ => 0
def t2 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨c, x, y, z⟩ => 0
def t3 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨_, x, _⟩ => 0
def t4 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨_, _, _, z⟩ => 0
def t5 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨c, _⟩ => 0
def t6 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨_, _⟩ => 0
def t7 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨_, ⟨_, ⟨_, _⟩⟩⟩ => 0
def t8 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨_, .mk x _⟩ => 0
def t9 (h : (c : Nat) ×' PProd (p c) (PProd (q c) (p c))) : Nat := match h with | ⟨_, h⟩ => 0

def t10 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨_, _, x, y⟩ => 0
def t11 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨c, _, x, y⟩ => 0
def t12 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨_, d, x, y⟩ => 0
def t13 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨c, d, x, y⟩ => 0
def t14 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨_, _, h⟩ => 0
def t15 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨c, _, h⟩ => 0
def t16 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨_, d, h⟩ => 0
def t17 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨_, h⟩ => 0
def t18 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨c, h⟩ => 0
def t19 (h : (c : Nat) ×' (d : Nat) ×' PProd (p c) (q d)) : Nat := match h with | ⟨_, ⟨_, h⟩⟩ => 0

def t20 (h : (c : Nat) ×' PSum (p c) (q c)) : Nat := match h with | ⟨_, .inl x⟩ => 0 | ⟨_, .inr _⟩ => 0
def t20n (h : (c : Nat) ×' PSum (p c) (q c)) : Nat := match h with | ⟨c, .inl x⟩ => 0 | ⟨c, .inr y⟩ => 0
def t21 (h : (c : Nat) ×' PSum (p c) (q c)) : Nat := match h with | ⟨_, _⟩ => 0

def s1 (h : (n : Nat) × Fin n × Fin n) : Nat := match h with | ⟨_, x, _⟩ => x.1
def s2 (h : (n : Nat) × Fin n × Fin n) : Nat := match h with | ⟨n, x, _⟩ => x.1
def s3 (h : (n : Nat) × Option (Fin n)) : Nat := match h with | ⟨_, some x⟩ => x.1 | ⟨_, none⟩ => 0
def s4 (h : (n : Nat) × Option (Fin n)) : Nat := match h with | ⟨n, some x⟩ => x.1 | ⟨_, none⟩ => 0
def s5 (h : (n : Nat) × Option (Fin n)) : Nat := match h with | ⟨n, some x⟩ => x.1 | ⟨n, none⟩ => 0
def s6 (h : (α : Type) × List α) : Nat := match h with | ⟨_, _ :: l⟩ => l.length | ⟨_, []⟩ => 0
def s7 (h : (α : Type) × List α) : Nat := match h with | ⟨α, _ :: l⟩ => l.length | ⟨α, []⟩ => 0
def s8 (h : (n : Nat) × Option (Fin n)) : Nat := match h with | ⟨0, _⟩ => 0 | ⟨_+1, some x⟩ => x.1 | ⟨_+1, none⟩ => 0
def s9 (h : (n : Nat) × Option (Fin n)) : Nat := match h with | ⟨0, _⟩ => 0 | ⟨n+1, some x⟩ => x.1 | ⟨n+1, none⟩ => 0

theorem trans {r : Nat → Nat → Prop} (h₁ : ∀ a, p a → ∃ b, q b ∧ r a b) (h₂ : ∀ b, q b → ∃ c, p c ∧ r b c) (a : Nat) (ha : p a) :
    ∃ b c, r a b ∧ r b c :=
  let ⟨_, hb, hab⟩ := h₁ _ ha
  let ⟨c, _, hbc⟩ := h₂ _ hb
  ⟨_, c, hab, hbc⟩
theorem byFun : (∃ c, p c ∧ q c) → ∃ c, q c := fun ⟨_, _, y⟩ => ⟨_, y⟩
theorem byIntro : (∃ c, p c ∧ q c) → ∃ c, q c := by
  intro ⟨_, _, y⟩
  exact ⟨_, y⟩
theorem byEquation : (∃ c, p c ∧ q c) → ∃ c, q c
  | ⟨c, _, y⟩ => ⟨c, y⟩
def inDo (h : (n : Nat) × Fin n × Fin n) : Option Nat := do
  let ⟨_, x, _⟩ := h
  return x.1

inductive Vec (α : Type) : Nat → Type where
  | nil : Vec α 0
  | cons {n : Nat} : α → Vec α n → Vec α (n + 1)
def v1 {α : Type} : (n : Nat) → Vec (α × α) n → Nat
  | _, .nil => 0
  | _, .cons (_, _) _ => 1
def v2 {α : Type} : (n : Nat) → Vec (α × α) n → Nat
  | 0, .nil => 0
  | n+1, .cons (_, _) _ => 1
def v3 (h : (n : Nat) × Vec (Fin n) n) : Nat := match h with
  | ⟨_, .nil⟩ => 0
  | ⟨_, .cons x _⟩ => x.1
def v4 (h : (n : Nat) × Vec (Fin n) n) : Nat := match h with
  | ⟨0, .nil⟩ => 0
  | ⟨n+1, .cons x _⟩ => x.1
def v5 (h : (n : Nat) × Vec (Fin n) n) : Nat := match h with
  | ⟨_, .nil⟩ => 0
  | ⟨_, .cons x v⟩ => x.1
def v6 (h : (n : Nat) × Vec (Fin n) n) : Nat := match h with
  | ⟨0, .nil⟩ => 0
  | ⟨_, .cons x _⟩ => x.1
def v7 (h : (n : Nat) × Vec (Fin n) n) : Nat := match h with
  | ⟨_, .nil⟩ => 0
  | ⟨n+1, .cons x _⟩ => x.1
def v8 (h : (n : Nat) × Vec (Fin n) n × Fin n) : Nat := match h with
  | ⟨_, .nil, _⟩ => 0
  | ⟨_, .cons x _, _⟩ => x.1
def v9 (h : (n : Nat) × Vec (Fin n) n × Fin n) : Nat := match h with
  | ⟨0, .nil, _⟩ => 0
  | ⟨n+1, .cons x _, _⟩ => x.1
def w1 (h : (n : Nat) × Fin n × Fin n) : Nat := match h with | ⟨_, Prod.mk x y⟩ => x.1 + y.1
def w2 (h : (n : Nat) × Fin n × Fin n) : Nat := match h with | ⟨n, Prod.mk x y⟩ => x.1 + y.1
def w3 (h : (n : Nat) × Fin n × Fin n) : Nat := match h with | ⟨_, p@(x, _)⟩ => x.1 + p.2.1
def w4 (h : (n : Nat) × Fin n × Fin n) : Nat := match h with | ⟨n, p@(x, _)⟩ => x.1 + p.2.1
def w5 (h : (n : Nat) × Fin n × Fin n) : Nat := match h with | ⟨.(_), x, y⟩ => x.1 + y.1
def w6 (h : (n : Nat) × Fin n × Fin n) : Nat := match h with | ⟨n, @Prod.mk _ (Fin n) x y⟩ => x.1 + y.1
def w7 (a : Nat) (h : (n : Nat) × Fin n × Fin n) : Nat := match a, h with | 0, ⟨_, x, _⟩ => x.1 | _, ⟨n, _, y⟩ => y.1
def w8 (a : Nat) (h : (n : Nat) × Fin n × Fin n) : Nat := match a, h with | 0, ⟨n, x, _⟩ => x.1 | _, ⟨_, _, y⟩ => y.1
def w9 (h : (n : Nat) × { x : Fin n // x.1 = x.1 }) : Nat := match h with | ⟨_, x, _⟩ => x.1
def w10 (h : (n : Nat) × { x : Fin n // x.1 = x.1 }) : Nat := match h with | ⟨n, x, _⟩ => x.1
def w11 (h : (α : Type) × List α) : Nat := match h with | ⟨_, @List.cons _ _ l⟩ => l.length | ⟨_, []⟩ => 0
def w12 (h : (α : Type) × List α) : Nat := match h with | ⟨α, @List.cons _ _ l⟩ => l.length | ⟨_, []⟩ => 0
def w13 (h : (α : Type) × List (List α)) : Nat := match h with | ⟨_, _ :: l⟩ => l.length | ⟨_, []⟩ => 0
def w14 (h : (α : Type) × List (List α)) : Nat := match h with | ⟨α, _ :: l⟩ => l.length | ⟨_, []⟩ => 0
def w15 (h : (α : Type) × α × List α) : Nat := match h with | ⟨_, _, _ :: l⟩ => l.length | ⟨_, _, []⟩ => 0
def w16 (h : (α : Type) × α × List α) : Nat := match h with | ⟨α, _, _ :: l⟩ => l.length | ⟨α, _, []⟩ => 0
def w17 (h : (α : Type) × Option α) : Nat := match h with | ⟨_, some _⟩ => 1 | ⟨_, none⟩ => 0
def w18 (h : (α : Type) × Option α) : Nat := match h with | ⟨α, some x⟩ => 1 | ⟨α, none⟩ => 0
end HiddenField
