---
title: "A lane venv on Homebrew's framework Python is refused only by the proof's install smoke"
state: "closed"
since: "v0.2.0-alpha.5"
workaround: >-
  Remove the refused `.venv` and build it on a relocatable interpreter before `uv sync` — the one
  the accepted root's `.venv` is built on, or another that `uv python list --only-installed` shows
  outside Homebrew: `uv venv --python <that interpreter>` then `uv sync --locked`.
---

A lane worktree whose `.venv` was made by `uv sync` while Homebrew's `python@3.14` was on `PATH`
gets a venv based on that interpreter: on this host `pyvenv.cfg` read `home =
/opt/homebrew/opt/python@3.14/bin`. The full proof runs most of its gates and then loses
`local-install-smoke` in 1.8 s with `hook_runtime_interpreter_source_unavailable`, and
`release-sbom` reports `gate_dependency_not_proven` behind it, so the whole round is lost at the
point where the environment is first copied rather than read in place.

The refusal comes from `require_python_image_source` in
`src/ethos/adapters/repo/runtime/materialization/python_environment.py`: the install smoke needs the
interpreter as a copyable, relocatable image source, and the check refuses a macOS framework build
by its non-empty `python_framework` fact. Homebrew's build is one. The sentence names the hook
runtime source and not the venv's base, so nothing in it points at the environment that was built.

Met 2026-12-15 in lane `work/20261215-known-defect-basetemp-under-xdist` at `42fe22a6c`: the first
proof round passed 30 gates and ended this way. The same lane, with `.venv` rebuilt on the
mise-installed 3.14 interpreter (`uv venv --python` pointing at it, then `uv sync --locked`), passed
the whole proof with 34 gates and none blocked. The accepted root's own `.venv` is built on that
interpreter, which is why a lane that copies nothing diverges without a word.

Found 2026-12-15 with the basetemp lane's first proof round.

Closed on 2026-12-16 by Change `interpreter-source-refusal`: the refusal names its cause beside its
code (`hook_runtime_interpreter_framework_build` for this case, or the identity or layout code),
each with its repair, and the full proof's readiness gate `interpreter-source` runs the same check
on the checkout's interpreter before the proof waits for its slot, so a lane built this way is
refused in seconds instead of after most of the proof.
