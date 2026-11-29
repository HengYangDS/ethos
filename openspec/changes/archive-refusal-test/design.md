# Design

## Context

OpenSpec 2.2.0 warns when a MODIFIED requirement's text is over 500 characters and longer than the
accepted text, and `--strict` turns the warning into a failure of the Change. OpenSpec 2.0.0 had no
such rule for a delta: it failed only the merged spec, after the archive had moved the files.
`lane archive-change` validates the selected Change before it starts the archive, so under 2.2.0 it
answers the over-long requirement with the Change's gap and no effect.

Read on 2026-11-30 at `73aeb5f08` in a scratch repository of the test's own fixture: a requirement
of 534 characters blocks with `openspec_validation_failed:change:fixture-change`, the outcome
`zero_effect`, `not_required`, `absent`, and the next action
`openspec status --change fixture-change --json`; the head, the Change directory and the worktree
are unchanged; `lane prewrite` passes for the delta. With the requirement at 445 characters the
same Change archives.

## Goals / Non-Goals

Goals:

- The test states what 2.2.0 does with the input, in the product's own outcome fields.
- The limit is held from both sides: the longer text is refused, the shorter one archives.

Non-Goals:

- Any change to the product or to an accepted requirement. The scenario `Merged canonical spec
  fails strict validation` of `command-plane` still describes what happens when the merge leaves
  an invalid spec; the over-long requirement no longer reaches the merge.
- The exact boundary. `tests/unit/openspec/test_archive_readiness.py` holds 499, 500 and 501
  characters against archive readiness.
- The native issue text in the archive result. The early refusal carries no diagnostics and its
  next action is `openspec status`, which does not name the delta. The requirement and the rule
  are read from the repair gate, `lane prewrite` for the delta, and the test holds them there.
  Whether the archive result should carry them is a separate question, noted for the release's
  known-defect review.

## Decisions

1. **One requirement, two lengths.** The old test wrote two long requirements and added a second
   requirement to the accepted spec to make the merge fail twice. Under 2.2.0 the merge is not
   reached, so the second requirement proves nothing; the test writes one requirement at six
   sentences, then at five. Alternative, not taken: keep the old fixture and change only the
   expected values, which would keep setup that no assertion reads.
2. **The compensated outcome keeps one owner.** The neighbouring test of a new capability without
   an authored Purpose already holds `mutated`, `completed`, the `spec` gap and the unchanged
   worktree through the public archive. Alternative, not taken: a second fixture that fails the
   merged spec, which would repeat that test.
3. **The repair is shown by doing it.** The old test asserted that the next action named
   `lane prewrite` and the delta. Under 2.2.0 the archive's next action is `openspec status`, so
   the new test asserts the whole outcome tuple, asks the repair gate for the delta, and holds what
   an agent reads there: one native issue, which names the requirement and its length, and a
   delta whose bytes the gate left alone. Then it performs the repair and archives. The issue is
   read with the product's own reader, `validation_issue_diagnostics`, which admits either
   envelope of OpenSpec's report and keeps only the blocking issues of rejected items.
   Alternative, not taken: walking the report's `items` in the test, a second copy of that
   reading that an unrelated INFO line or the other envelope would break. The case therefore
   holds exactly one blocking issue, not an empty rest of the report: OpenSpec adds an INFO line
   to a Change for reasons that have nothing to do with this refusal, and the gap itself already
   names the one rejected item.
4. **The refusal's cause is asserted, not inferred.** The one issue is OpenSpec's own, for
   `Governed fixture` and for its length, so a Change refused for another reason fails the test
   even when it reports the same gap. The accepted requirement is 64 characters; six sentences of
   89 are 534 and five are 445.

## Risks / Trade-offs

- The test follows OpenSpec's limit of 500 characters through the sentence it repeats (89
  characters). A release that moves the limit fails this test and the readiness cases together,
  which is the signal that the changelog's adopter note needs a new reading.
