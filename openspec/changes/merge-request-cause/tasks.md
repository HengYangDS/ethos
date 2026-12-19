# Tasks

## 1. Name the differing fields

- [ ] 1.1 Add `differing_fields` and `refuse_stale_request` to the merge effect, and refuse through
      them at both `recognized_merge` sites; done when a mismatching record refuses
      `merge_request_stale:<fields>`.
- [ ] 1.2 Route the continue preview and the replay check in the lane merge module through the same
      comparison; done when a changed `--subject` refuses `merge_request_stale:subject`.
- [ ] 1.3 State the detail in the `merge_request_stale` row of the gap registry.

## 2. Verify

- [ ] 2.1 A unit test of the effect asserts the named fields; a lifecycle test asserts the subject
      case through the public command.
- [ ] 2.2 The lane's impacted tests, the architecture tests and the static checks pass.
