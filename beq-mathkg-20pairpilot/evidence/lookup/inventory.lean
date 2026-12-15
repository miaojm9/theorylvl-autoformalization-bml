import Mathlib
open Lean Elab Command
run_cmd
  let env ← getEnv
  let mut names : Array String := #[]
  for (n, ci) in env.constants.toList do
    if let .thmInfo _ := ci then
      if let some idx := env.getModuleIdxFor? n then
        if (env.header.moduleNames[idx.toNat]!).getRoot == `Mathlib then
          names := names.push n.toString
  IO.FS.writeFile "/Users/michaelmiao/autoformalization-deps/beq-released-pilot/run1/raw/mathlib-names.txt" (String.intercalate "\n" names.toList)
