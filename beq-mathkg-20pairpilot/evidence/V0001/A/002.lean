import Mathlib
open Topology Filter Real Complex TopologicalSpace Finset
open scoped BigOperators

set_option autoImplicit false
set_option maxHeartbeats 200000



theorem base_theorem (f : ℝ → ℝ) (E : Set ℝ) (h₁ : IsClosed E) (h₂ : ContinuousOn f E) : ∃ (g : ℝ → ℝ), Continuous g ∧ ∀ x ∈ E, f x = g x := by sorry

theorem reformulated_theorem {E : Set ℝ} (hE : IsClosed E) {f : ℝ → ℝ} (hf : ContinuousOn f E) : ∃ g : ℝ → ℝ, Continuous g ∧ ∀ x ∈ E, g x = f x := by  
  intros
  symm_saturate
  assumption