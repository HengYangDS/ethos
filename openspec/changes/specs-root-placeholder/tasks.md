## 1. Admission

- [ ] 1.1 Recognize the removal of one empty regular member of `openspec/specs/` as an exact repair in `root_repair.py`. Done when a prewrite with that removal alone passes and names `openspec_specs_root_entry_unexpected:<name>`, and a member with content or a patch with another path is refused (`tests/unit/openspec/lifecycle/test_root_repair.py`).

## 2. Records

- [ ] 2.1 State the fix under `[Unreleased]` in `CHANGELOG.md`. Done when the entry names the gap and that a repository holding such a placeholder can remove it.
- [ ] 2.2 Run `openspec validate specs-root-placeholder --strict`. Done when it passes.

## 3. Consumer acceptance

- [ ] 3.1 After landing, tell the session that governs Symphron; it removes `openspec/specs/.gitkeep` in its lane with a candidate runtime of this Change. Done when its prewrite of the removal passes.
