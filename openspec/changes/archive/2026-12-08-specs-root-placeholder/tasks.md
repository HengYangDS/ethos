## 1. Admission

- [x] 1.1 Recognize the removal of one empty regular member of `openspec/specs/` as an exact repair
  in `root_repair.py`. Done when a prewrite with that removal alone passes and names
  `openspec_specs_root_entry_unexpected:<name>`, and a member with content, a patch with another
  path, a second deleted path or a symlink is refused
  (`tests/unit/openspec/lifecycle/test_root_repair.py`). Done: `5239b46a3`; the removal alone
  passes and names the gap; the other shapes refuse, and a configuration observation that did not
  read `pass` derives no repair. A later reader found two checks that could not act: a strict-subset
  test that no input can falsify, and an `S_ISREG` lstat test the `is_symlink`/`is_file` pair above
  it already covers for every member it could see; both were deleted. The symlink refusal is pinned
  by `is_symlink` alone, and the apply side needs no second guard: `git apply` refuses a deletion
  whose path became a link with `wrong type` (executed 2026-12-06 on a scratch repository).

## 2. Records

- [x] 2.1 State the fix under `[Unreleased]` in `CHANGELOG.md`. Done when the entry names the gap
  and that a repository holding such a placeholder can remove it. Done: `838cecec6`, under Fixed.
- [x] 2.2 Run `openspec validate specs-root-placeholder --strict`. Done when it passes. Done:
  `openspec validate specs-root-placeholder --strict` passes.

## 3. Consumer acceptance

- [x] 3.1 After landing, tell the session that governs Symphron; it removes
  `openspec/specs/.gitkeep` in its lane with a candidate runtime of this Change. Done when its
  prewrite of the removal passes. Done: Symphron's prewrite of the removal passed on 2026-12-06
  with reason `native_reference_relocation_preserved` and no required gap (read back from that
  session's transcript); the removal is its commit `08dfbd8`.
