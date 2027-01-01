import Mathlib.Analysis.Complex.UpperHalfPlane.Manifold

open scoped Manifold
open UpperHalfPlane
theorem m1 {f : ℍ → ℂ} (hf : MDiff f) : MDiff f := hf
theorem m2 {f : ℍ → ℂ} : MDiff f → True := fun _ => trivial
theorem m3 {f g : ℍ → ℂ} (hf : MDiff f) (hg : MDiff g) : MDiff f ∧ MDiff g := ⟨hf, hg⟩
def m4 (f : ℍ → ℂ) : Prop := MDiff f
theorem m5 {f : ℍ → ℂ} : m4 f ↔ MDiff f := Iff.rfl
