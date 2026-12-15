import Mathlib
open Topology Filter Real Complex TopologicalSpace Finset
open scoped BigOperators

set_option autoImplicit false
set_option maxHeartbeats 200000

example (_input : ((∀ {E : Set ℝ} (hE : IsClosed E) {f : ℝ → ℝ} (hf : ContinuousOn f E),
  ∃ g : ℝ → ℝ, Continuous g ∧ ∀ x ∈ E, g x = f x) : Prop)) : True := True.intro
