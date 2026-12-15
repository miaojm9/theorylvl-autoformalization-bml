import Mathlib
open Topology Filter Real Complex TopologicalSpace Finset
open scoped BigOperators

set_option autoImplicit false
set_option maxHeartbeats 200000

theorem transport
    (offered : (∀ {E : Set ℝ} (hE : IsClosed E) {f : ℝ → ℝ} (hf : ContinuousOn f E),
  ∃ g : ℝ → ℝ, Continuous g ∧ ∀ x ∈ E, g x = f x)) :
    (∀ (f : ℝ → ℝ) (E : Set ℝ) (h₁ : IsClosed E) (h₂ : ContinuousOn f E),
  ∃ (g : ℝ → ℝ), Continuous g ∧ ∀ x ∈ E, f x = g x) := by
  intros
  trace_state
  apply offered
  all_goals (try simp only [ContinuousMap.subalgebra_topologicalClosure_eq_top_of_separatesPoints] at *)
  all_goals first | assumption | rfl | tauto | omega

#print axioms transport
