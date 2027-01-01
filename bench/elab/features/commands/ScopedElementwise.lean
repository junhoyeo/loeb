-- lean: accept
import Mathlib.Tactic.CategoryTheory.Elementwise

open CategoryTheory

universe u

structure Carrier where
  type : Type u

structure Carrier.Map (X Y : Carrier.{u}) where
  toFun : X.type → Y.type

instance : Category.{u} Carrier.{u} where
  Hom := Carrier.Map
  id _ := ⟨id⟩
  comp f g := ⟨g.toFun ∘ f.toFun⟩

instance (X Y : Carrier.{u}) : FunLike (Carrier.Map X Y) X.type Y.type where
  coe := Carrier.Map.toFun
  coe_injective := by rintro ⟨f⟩ ⟨g⟩ h; exact congrArg _ h

@[instance_reducible]
def concrete : ConcreteCategory Carrier.{u} Carrier.Map where
  hom f := f
  ofHom f := f

attribute [local instance] concrete in
@[elementwise nosimp]
theorem squareIn {X Y Z : Carrier.{u}} (f : X ⟶ Y) (g : Y ⟶ Z) (h : X ⟶ Z) (w : f ≫ g = h) :
    f ≫ g = h := w

@[elementwise nosimp]
theorem squareOut {X Y Z : Carrier.{u}} (f : X ⟶ Y) (g : Y ⟶ Z) (h : X ⟶ Z) (w : f ≫ g = h) :
    f ≫ g = h := w
