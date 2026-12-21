# Design

## Context

See proposal.md — Why. Two read-only measurements at dev `2dca279f2` supply the candidates:

- the 2026-12-20 mechanical scans in `build/runtime/work/retrospective-20261219/t22_scan*.py`
  (exact duplicate bodies, unreferenced definitions, repeated literals);
- the 2026-12-21 OCR rerun of the 170 files the 2026-12-17 review left unreviewed, in
  `build/runtime/work/t22-ocr-20261221/comments.md`: 157 comments (27 high, 103 medium, 27 low;
  77 bug, 32 maintainability, 42 test, 6 security). The OCR review was again budget-limited: 93
  of the 170 files ended with a warning, so its comments are a lower bound.

The maintainability comments that name a behaviour owned by an existing function are the parallel
mechanisms T-22 is about. Each candidate was read against its owner, and only those whose swap
keeps every record, refusal reason and verdict identical are in this Change.

## Goals / Non-Goals

- Goal: remove every verified behaviour-preserving duplication or dead definition the two
  measurements name, and record the measured deletion count.
- Non-goal: fixing the OCR defect findings (they change a verdict or add a refusal and are
  outside the freeze); moving hand-built tests onto shared builders; touching persisted formats.

## Decisions

1. **Swap to the existing owner, add nothing.** Each changed site calls the function that already
   owns the behaviour; no helper, module or rule is added.
2. **`custody.py` and `orchestration.py` use `is_sha256_hex`.** Both call sites pass strings
   (`custody.py` checks `evidence_refs` strings and directory entry names; `orchestration.py`
   already guards `isinstance(entry["sha256"], str)`), so the accepted set is identical.
3. **`handoff/package.py._artifact` uses `file_sha256`.** Same digest; reads in chunks instead of
   loading a whole artifact into memory. `_content_id` keeps `hashlib` on encoded JSON.
4. **`branch_roles._declared_renames` uses `legacy_role_names`.** The owner returns the same
   role-to-legacy-name mapping, except that a declared role whose value is the empty string is
   skipped; the local loop mapped it to `refs/heads/`, which is not a ref. This is a narrowing.
5. **Excluded swaps, because each changes a verdict on some input:** `release.py:487` (its
   `unknown` set includes `ProcessExecutionError` outcomes and gap names that `error_verdict`
   does not), `linked_admission._unbound_path_gaps` (the local `resolve()` may raise where
   `_names_root` returns False), `archive_transition._object_id` (returns any revision's stdout;
   `resolve_revisions` resolves objects), `git_refusal.refuse_git` (carries an `observation`
   payload the `refusal` helper does not build).
6. **OCR-reported dead names that are live stay.** `ISSUE_DATA_REF` and `LIFECYCLE_COMMIT_ROLES`
   in `contracts/branch/roles.py` are imported by `repository/release/publication.py`,
   `adapters/admission/issue_data.py` and `application/inspection.py`.

## Risks / Trade-offs

- [A shared helper differs on malformed input] → the unit tests of each touched module pass; the
  only accepted difference is the empty legacy role name in decision 4.
- [The measured saving is small, about 25 lines across product and tests] → the Change records it
  as the measurement T-22 owed; the ceiling question then goes to the recheck reading (plan item
  8), not to more deletion here.

## Migration Plan

None: no persisted format, CLI surface, record or report key changes.
