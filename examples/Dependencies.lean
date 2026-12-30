-- A transparent universe-polymorphic dependency, then a theorem that uses
-- it at two different universe levels. No built-in identity shortcut.
namespace LoebSample

def echo {α : Sort u} (x : α) : α := x

theorem twice (P : Prop) (p : P) : echo P := echo p

theorem prepend {α : Type u} (x : α) (xs : List α) :
    echo (List.cons x xs) = List.cons x xs :=
  twice _ (Eq.refl _)

end LoebSample
