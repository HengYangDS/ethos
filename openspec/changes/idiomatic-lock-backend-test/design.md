# Design

## Context

`test_native_idiomatic_declaration_survives_locked_input_isolation` holds that a version which
`package.json` owns survives the product's isolation: `repository_mise_files` carries the file into
the disposable copy; native mise there, in safe mode and offline, reports the tool active and
installed from the idiomatic file, without a warning; the locked environment runs it; and the same
declaration without the file is refused. The case did this for two tools, `node` as the runtime
and `npm` as the package manager, with a lock entry of its own for `npm`.

Read on 2026-11-30 at `aaaf28eff` with mise 2026.11.15:

- The case fails. mise warns that the lock "locks npm@12.2.3 to npm:npm, which needs its config
  to be trusted; ignoring the entry", then that `npm@12.2.3` is not in the lockfile, and its
  answer holds `node` alone.
- Native trust does not change that in safe mode. With the copy's configuration or the copy's
  directory named in `MISE_TRUSTED_CONFIG_PATHS`, the same two warnings come; with the same trust
  and safe mode off, `npm` resolves and no warning comes.
- `mise registry npm` prints `aqua:npm/cli npm:npm`. With the entry bound to `aqua:npm/cli`, or
  without a backend, safe-mode resolution of the untrusted root returns `node` and `npm` active
  and installed with no warning. `mise bin-paths` then lists the directory of `node` alone, and
  `mise which npm` answers "No executable found for configured tool: npm": the installed version
  "does not provide this executable with its current backend metadata".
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

- The case holds what the product does for the versions that idiomatic files own, for more than
  one enabled tool, under the mise releases on both sides of 2026.11.15.
- The fixture states no fact that mise owns.

Non-Goals:

- Any change to the product or to an accepted requirement. Resolution stays in safe mode, and
  trust stays mise's decision, as `quality` requires.
- A case for the refusal itself. That a lock entry for a fallback backend needs trust is mise's
  rule, and mise's own suite holds it.
- The next action of the product's refusal for a repository that takes a package manager from
  `package.json` with a lock entry for a fallback backend. The refusal carries mise's hint to run
  `mise trust`, which does not help in safe mode. No governed repository declares that today; the
  question goes to the release's known-defect review.

## Decisions

1. **The package manager leaves the case.** The case keeps `node`, whose backend is mise's own
   and needs no trust, and declares no package manager. What the product does for an idiomatic
   file is the same for every tool that the file names: it carries the file, passes the enabled
   tools to native mise and runs mise in the copy; the case holds each of these, and a scratch
   copy shows it: six mutants of the product and eight of the fixture each fail it.
   Alternatives, not taken:
   - The registry's selection in the lock entry, read from `mise registry npm`. Resolution then
     passes and the locked environment does not: the `aqua` backend finds the executable through
     package metadata, so a stand-in would copy that layout out of mise's sources.
   - Trust for the case's root, which changes nothing in safe mode.
   - Safe mode off for the case, which would test another resolution than the product's.
   - Another package manager whose backend is mise's own, which would test how mise reads the
     `packageManager` field and nothing of ETHOS.
2. **The case keeps two enabled tools.** `python` takes the place of `npm`: the packaged lock
   holds it with mise's own backend, and `.python-version` owns its version. With `node` alone no
   test of ETHOS would enable more than one tool, and the suite would no longer hold that every
   enabled name reaches native mise. The independent review of this lane found that, and a scratch
   copy showed it: a product that passes only the first name, only the last, or joins the names
   with another separator passed the one-tool case and fails this one. The case's last sentence
   withholds both idiomatic files, since a tool whose file remains still resolves. The alias
   `npm = "npm:npm"`, which no assertion read, leaves the configuration.

## Risks / Trade-offs

- No test of ETHOS resolves a package manager from `package.json` any more. A defect that only
  such a tool shows would reach an adopter first; no governed repository declares one, and a
  repository that does needs a lock entry for the registry's backend and that backend's real
  install, which only a hosted or a networked run can provide.
- The hosted checks select the mise that the CI policy pins, which may be older than 2026.11.15.
  The case no longer depends on the rule that changed, so it is expected to pass there; the
  hosted runs of the lane's head are the evidence.
