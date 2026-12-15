import Mathlib
open Topology Filter Real Complex TopologicalSpace Finset
open scoped BigOperators

set_option autoImplicit false
set_option maxHeartbeats 200000

example (_input : ((∀ (f : ℝ → ℝ) (E : Set ℝ) (h₁ : IsClosed E) (h₂ : ContinuousOn f E),
  ∃ (g : ℝ → ℝ), Continuous g ∧ ∀ x ∈ E, f x = g x) : Prop)) : True := True.intro
