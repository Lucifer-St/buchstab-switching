import ChenSections
import Lean.Util.CollectAxioms

open Lean Elab Command

#check (ChenSections.section_two_under_grh :
  ChenSections.GeneralizedRiemannHypothesis → ChenSections.Manuscript.LowerProposition)
#check (ChenSections.section_three_under_grh :
  ChenSections.GeneralizedRiemannHypothesis → ChenSections.Manuscript.UpperProposition)

/- Check every exported theorem in the project namespace and print its dependencies. -/
run_cmd do
  let env ← getEnv
  let names := env.constants.fold (init := #[]) fun names n info =>
    if (`ChenSections).isPrefixOf n && info.isTheorem && !n.isInternal then names.push n else names
  if names.isEmpty then throwError "No ChenSections theorems found"
  let allowed := #[`propext, `Classical.choice, `Quot.sound]
  for n in names.qsort Name.lt do
    let dependencies ← collectAxioms n
    unless dependencies.all (allowed.contains ·) do
      throwError "{n} uses unapproved axioms {dependencies}"
    logInfo m!"AUDITED {n} {dependencies}"
  logInfo m!"AUDIT COUNT {names.size}"
