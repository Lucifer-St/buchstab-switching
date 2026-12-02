import Statements
import ChenSections
open Lean Elab Command Meta
set_option pp.all true
set_option pp.funBinderTypes true
run_cmd liftTermElabM do
  let ctor ← getConstInfoCtor ``ChenSections.GeneralizedRiemannHypothesis.mk
  let .forallE _ _ (.forallE _ t₂ _ _) _ := ctor.type | throwError "unexpected ctor"
  let some v ← pure (← getConstInfo ``PrimitiveDirichletLZerosOnLine).value? | throwError "no value"
  logInfo m!"FIELD {t₂}"
  logInfo m!"UPSTREAM {v}"
