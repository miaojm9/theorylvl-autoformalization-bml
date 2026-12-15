import Lean
open Lean Lean.Elab

unsafe def main : IO Unit := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let ctx := Parser.mkInputContext "import Mathlib\n" "Base.lean"
  let (h, _, msgs) ← Parser.parseHeader ctx
  let (base, msgs) ← processHeader h {} msgs ctx
  Language.reportMessages msgs {} true
  if msgs.hasErrors then throw (IO.userError "Mathlib import failed")
  let stdin ← IO.getStdin
  let stdout ← IO.getStdout
  repeat
    stdout.putStrLn "READY"
    stdout.flush
    let file ← stdin.getLine
    if file.isEmpty then break
    let code ← IO.FS.readFile file.trim
    let ctx := Parser.mkInputContext code "Pilot.lean"
    let (header, ps, msgs) ← Parser.parseHeader ctx
    let env ← if code.startsWith "import Mathlib" then pure base else do
      let (env, _) ← processHeader header {} msgs ctx
      pure env
    let st ← IO.processCommands ctx ps (Command.mkState (env.setMainModule `Pilot) msgs {})
    Language.reportMessages st.commandState.messages {} true
