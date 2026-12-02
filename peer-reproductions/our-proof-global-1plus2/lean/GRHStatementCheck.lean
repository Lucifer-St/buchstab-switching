import Statements
import ChenSections
open Lean Elab Command Meta

/- Same field assignment as ChenSections/CheckedUpstream.lean, with the upstream
   statements as hypotheses instead of the upstream proofs. -/
example (h₁ : RiemannHypothesis) (h₂ : PrimitiveDirichletLZerosOnLine) :
    ChenSections.GeneralizedRiemannHypothesis where
  riemann := h₁
  primitive_zero_on_line := h₂

/- Structural comparison of the field types with the upstream statements. -/
run_cmd liftTermElabM do
  let ctor ← getConstInfoCtor ``ChenSections.GeneralizedRiemannHypothesis.mk
  let .forallE _ t₁ (.forallE _ t₂ _ _) _ := ctor.type | throwError "unexpected ctor"
  let some v ← pure (← getConstInfo ``PrimitiveDirichletLZerosOnLine).value? | throwError "no value"
  logInfo m!"riemann field type == RiemannHypothesis : {t₁ == mkConst ``RiemannHypothesis}"
  logInfo m!"primitive field type == PrimitiveDirichletLZerosOnLine body (Expr ==, binder names ignored) : {t₂ == v}"
  logInfo m!"isDefEq : {← isDefEq t₂ v}"
