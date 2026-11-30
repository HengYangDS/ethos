# Design

## Context

`test_native_idiomatic_declaration_survives_locked_input_isolation` holds that a version which
`package.json` owns survives the product's isolation: `repository_mise_files` carries the file into
the disposable copy, and native mise there, in safe mode and offline, reports `node` and `npm`
active and installed at those versions without a warning. The case builds its own root: a mise
configuration that enables the idiomatic version file for both tools, the packaged lock with one
entry added for `npm`, and a `package.json` that names the runtime and the package manager.

Read on 2026-11-30 at `aaaf28eff` with mise 2026.11.15:

- The case fails. mise warns that the lock "locks npm@12.2.3 to npm:npm, which needs its config
  to be trusted; ignoring the entry", then that `npm@12.2.3` is not in the lockfile, and its
  answer holds `node` alone.
- Native trust does not change that in safe mode. With the copy's configuration or the copy's
  directory named in `MISE_TRUSTED_CONFIG_PATHS`, the same two warnings come; with the same trust
  and safe mode off, `npm` resolves and no warning comes.
- `mise registry npm` prints `aqua:npm/cli npm:npm`. With the entry bound to `aqua:npm/cli`, with
  or without the alias, the product's safe-mode resolution of the untrusted root returns `node`
  and `npm`, each active and installed, and mise prints nothing on standard error.
- The product's own resolution over the real declarations of eight governed checkouts, two of
  which alias `npm` to `npm:npm` and select it under `[tools]` of a trusted root, returns every
  declared tool with no warning. None of the fifteen governed checkouts that were read enables an
  idiomatic version file.
- Of the 520 test files, this case is the one failure: 429 passed in the pre-check of another
  lane cut from the same commit, and the other 91 were run on `aaaf28eff`.

The last full proof that passed ran earlier on the same day, before the selected mise moved to
2026.11.15.

## Goals / Non-Goals

Goals:

- The case holds what it was written for, the versions that `package.json` owns, under the mise
  releases on both sides of 2026.11.15.
- The fixture states no fact that mise owns: which backend the registry selects is asked of mise.

Non-Goals:

- Any change to the product or to an accepted requirement. Resolution stays in safe mode, and
  trust stays mise's decision, as `quality` requires.
- A case for the refusal itself. That a lock entry for a fallback backend needs trust is mise's
  rule, and mise's own suite holds it.
- The next action of the product's refusal for a repository that takes `npm` from `package.json`
  with a lock entry for a fallback backend. The refusal carries mise's hint to run `mise trust`,
  which does not help in safe mode. No governed repository declares that today; the question goes
  to the release's known-defect review.

## Decisions

1. **The backend is read from native mise.** The case runs `mise registry npm` with the selected
   executable and writes the first backend it prints into the lock entry. Alternatives, not
   taken: the literal `aqua:npm/cli`, a second copy of a fact in mise's registry, which a registry
   change would turn false; an entry without a backend, which mise accepts today and which is not
   a lock that mise writes; trusting the test's root, which changes nothing in safe mode; and
   leaving safe mode for the case, which would test another resolution than the product's.
2. **The alias leaves the fixture.** The case declared `npm = "npm:npm"` under `[tool_alias]`.
   With the alias and the registry's selection in the lock entry the case passes as well, so the
   alias decides nothing in it, and beside that entry it would name a backend that the lock does
   not use.

## Risks / Trade-offs

- The case now runs one more native command. It is a read of mise's embedded registry and needs
  no network.
- A mise release that changes how `mise registry <tool>` prints its answer fails the case at the
  line that reads it, not at an assertion about versions. The line is the one place to repair.
- The hosted checks select the mise that the CI policy pins, which may be older than 2026.11.15.
  The registry's selection is the backend that every release takes without trust, so the same
  fixture is expected to pass there; the hosted runs of the lane's head are the evidence.
