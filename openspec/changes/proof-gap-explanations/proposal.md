# Proposal

## Why

A blocked proof says which obligation failed and not what would meet it. Three findings, all met
by one governed repository's session on 2026-12-11 while proving an archived Change on head
`a7cbc52`:

- A proof of a repository whose behaviour evidence does not measure one of its Python sources is
  refused with `quality_obligation_unproven:behavior` alone. The gate's own report, two layers
  down in the artifact, already carries the answer: `unclaimed_paths:
  ["publication/diagnostics/page-diagnostics.py"]` against a `selected_paths` that names two
  other files. The reader had to unpack the artifact JSON, find the check and read a provider
  report to learn which path was missing.
- The result's next action was `ethos plan --changed --json`. Run on that head it reported
  `state: no_changes`, `required_gaps: []`, and no policy at all: it answers for a changed path,
  and no path had changed. A blocked proof therefore named a command that reads as a clean result.
- The same head proved twice, with `--change page-diagnostics` and without, differs in five leaf
  values (artifact path, digest, size, one footprint root) and in nothing else. A blocked result
  carries no `openspec_lifecycle` and no `changed_paths`, so a reader could not tell from the
  result whether the selected Change had any effect.

The rule that an axis is proven only when its verifier claims exactly the observed subjects is
sound and stays. What is missing is the explanation of a refusal and a next step that answers it.

## What Changes

- `quality_obligation_gaps` keeps its result; a new `quality_obligation_detail` returns, per
  unproven axis, the declared subjects, the observed ones, those unclaimed and those extra.
- A proof refused for a quality obligation carries that detail in `data.quality_obligation_detail`.
- The remediation table names, for `quality_obligation_unproven:<axis>`, the field that holds the
  unclaimed subjects and the evidence that must measure them, so the proof's next action answers
  the gap instead of naming a plan of changed paths.
- A blocked proof that reached its gates carries `openspec_lifecycle` and `changed_paths` in
  `data`, as a passing one does.
- Regressions for the detail and for the two fields.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality`: the refusal of a code-correctness axis states the subjects its evidence did not
  claim, and its repair names the evidence that must measure them.

## Impact

One policy module, one proof assembly point, one remediation row and the result's `data` for a
blocked proof. No gap name changes, so every existing reader of `quality_obligation_unproven:<axis>`
keeps its result.

Out of scope: how a repository declares its coverage sources, and whether `--change` should narrow
a proof's scope. The first belongs to the governed repository; the second would let a Change choose
its own verification.
