# Tasks

## 1. Command rendering

- [x] 1.1 Render every `--root` command in remediation guidance, landing continuation, closeout,
      current resolution and authority, abandonment and hook admission with `shlex.join`; a
      recovery rendered for a root with a space splits back to that root, in
      `tests/unit/admission/current/test_public_projection.py`. Done in `368bb4f45`; the case
      failed on the unfixed source and passes (`test-rvd-red.out`, `rvd-t4` 102 passed).

## 2. Host listing

- [x] 2.1 Take each listed ticket's state from its position among the held locks in
      `HostQueue.entries`; a ticket behind an unreadable live record lists as `waiting`, in
      `tests/unit/gates/test_host_place_lifetime.py`. Done in `368bb4f45`; red then green as 1.1.

## 3. One identity reading

- [x] 3.1 Keep the observed `HolderIdentity` in `CurrentAuthority`, derive `identity_basis` from it
      and pass it to `identity_step`; a recovery read after the lineage changes names the step of
      the reading that decided the gaps, in `test_public_projection.py`. Done in `368bb4f45`,
      the status command reused in `15c81124d`; red then green as 1.1.

## 4. Reports and tests

- [x] 4.1 Report a rebind's `lease` only when its verdict passes; a store-refused apply reports an
      empty Lease, in `tests/unit/lanes/lease/test_rebind.py`. Done in `368bb4f45`; red then
      green as 1.1.
- [x] 4.2 Classify a representative `openspec/changes/<change>/tasks.md` in
      `tests/architecture/test_format_selection.py` instead of the checkout's active Changes; the
      test passes on the lane. Done in `368bb4f45`, the tracked task lists kept in `568c0527c`
      (`rvd-t5` 109 passed).
- [x] 4.3 Report a publication request's `size_bytes` as `len(payload)` and call `stream_text` at
      the four decoding copies; their existing tests pass. Done in `368bb4f45`; architecture
      tests pass on content `98d44a81b` (stamp 07:58:46).
- [x] 4.4 Read a separator inside a parameter expansion, and a step that opens with an empty line,
      as one command in `inline_shell`; the cases in
      `tests/unit/repository/test_paradigm_orchestration.py` pass, a substitution among them.
      Done in `368bb4f45`, `15c81124d` and `568c0527c`; an old-against-new comparison of 28
      inputs flips only the intended shapes.
- [x] 4.5 Record the user-visible fixes under `[Unreleased]` in `CHANGELOG.md`. Done in
      `368bb4f45`.

## 5. Review

- [x] 5.1 One independent review of the whole change, its findings answered in code or in this
      design. A fresh agent session and `ocr` read the change; their five findings are answered in
      `15c81124d` and `568c0527c`, and `ocr` read the answers with no comment
      (`review-15c81124d-568c0527c`).

## Workflow follow-up

- Archive, full proof, landing and retirement follow the lane workflow; they are not task boxes.
