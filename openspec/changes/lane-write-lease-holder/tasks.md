# Tasks

## 1. Holder identity derivation

- [x] 1.1 Add the holder identity resolver that derives `(runtime, session_id, control_pid, control_started_at)` from the calling process's ancestor chain, reading the session marker from that ancestor's own process environment (`ps eww -p <pid>` on macOS, `/proc/<pid>/environ` on Linux) after a table read that carries none. Verify: `tests/unit/adapters/test_holder_identity.py` covers a session under a harness, a mistyped chain and a broken one (10 passed, 12-12 13:2x).
- [x] 1.2 Prove the inherited environment is not an identity source: a regression starts a child that sets the marker variable to another session's id before invoking the resolver, and the resolver still reports the ancestor's id. Verify: `test_an_exported_marker_does_not_change_the_derived_identity` and the shell-export case pass.
- [x] 1.3 Report the identity basis (`derived` or `declared`) wherever the transition decision basis is emitted. Verify: one test asserts each basis appears for its case and that `declared` never accompanies an enforcement claim. (holder/lease decision tests pass; admission 471, lanes 758, cli 67 passed, 12-12 14:3x)

## 2. Lease holder binding

- [x] 2.1 Extend the Lease payload with `holder_binding` through the repository's versioned local-state evolution path, leaving older payloads readable. Verify: tests read a pre-change payload, a bound payload, and reject a malformed binding. (contract and storage round-trip tests pass, 120 passed 12-12 15:2x; 12-13 00:4x the binding moved from an added `leases` column to its own `lease_bindings` table after a copy of this host's state showed the column broke the installed release — `build/evidence/lane-write-lease-holder/state-compat-note.md`.)
- [x] 2.2 Record the binding at every mint: `lane start`, `lane lease reacquire`, `lane lease takeover`, and the target side of `lane handoff transfer`. Each refuses when the declared `--holder-ref` contradicts the derived identity. Verify: one test per mint asserts the stored binding and the refusal when the ref is another session's. (one binding test and one contradiction test per site pass; focused suites 130 passed 12-12 15:4x; every file under tests/unit/lanes passed in turn with the rebuilt lane venv, 40 files, 12-12 17:5x)
- [x] 2.3 Add `lane lease rebind` (preview, then `--authorize --apply`) that adds the binding to an unbound generation of the caller's own lane and refuses otherwise. Verify: tests cover preview, apply, wrong caller, and already-bound no-op. (six tests in tests/unit/lanes/lease/test_rebind.py pass 12-12 17:5x; `ethos lane lease rebind --help` reaches the command)

## 3. Write admission on the derived identity

- [x] 3.1 Route every holder comparison through one admission function: `work_lane_transition_gaps`, `lease/operation.py`, `lease/acquisition.py`, `lease/takeover.py`, `landing.py`, `merge.py`, and the MCP server's actor guard. Verify: a test per call site blocks a caller with another session's label and admits the holder. (79 files run in turn 12-12 21:5x–23:0x, `build/evidence/lane-write-lease-holder/3.1-per-file.log`; `test_release.py` and `test_contracts_closeout.py` failed only inside batch runs and pass alone on the same tree — `test_release.py` 30/30 at 23:2x — so the full proof that precedes the landing is their acceptance record.)
- [x] 3.2 Refuse a lease without a binding with a stable gap and the rebind or takeover request as recovery; leave the lease, worktree and index unchanged. Verify: a test over a pre-change lease asserts the gap, the recovery text and no mutation. (11 passed 12-12 21:3x: `tests/unit/admission/current/test_public_projection.py::test_an_unbound_lease_continues_to_its_rebind_preview` asserts the reason and the preview `lane lease rebind` step; the archive mapping test reports `lease_unbound` with that step.)
- [x] 3.3 Replace `lease_actor_mismatch` where it means identity with the holder-mismatch gap that names the actual holder, and keep the archive/tooling mapping current. Verify: contract and tooling tests find no remaining identity comparison on the raw string. (`rg lease_actor_mismatch src tests` returns nothing at 23:0x; the archive mapping carries `lease_holder_mismatch`/`lease_binding_missing`; `gaps.toml` registers `lease_binding_missing` and no `*_actor_mismatch`.)

## 4. Regression and acceptance

- [x] 4.1 End-to-end regression on this host: session A holds a lane; a process under session B presents A's ref and is blocked at prewrite; the same process succeeds after an authorized takeover. Verify: the test drives real subprocesses and asserts both outcomes and an unchanged lane in the blocked case. (`tests/unit/lanes/test_lane_write_lease_holder.py` 1 passed 12-12 22:1x; blocked gap `lease_holder_mismatch:work/feature` with lease, HEAD and status unchanged, then generation 2 held and bound to B admits the same command; evidence and the forged-ancestor residual in `build/evidence/lane-write-lease-holder/4.1-note.md`.)
- [ ] 4.2 Run the repository's current checks on the changed head: `ethos prove --readiness --execute`, `nox -s module_layout`, the architecture tests and the suites of the touched modules. Verify: each exits 0.

## Workflow follow-up

- After landing, rebind each active lane on this host (`lane lease rebind`), confirm `lane status` reports the binding, and record the migration in the defect entry's state.
- Archive the Change, then retire its Work Lane through the native retirement path.
- Update the session instruction recorded in `lease-actor-must-be-own-session` to derive identity or hand off, replacing the string-passing guidance.
