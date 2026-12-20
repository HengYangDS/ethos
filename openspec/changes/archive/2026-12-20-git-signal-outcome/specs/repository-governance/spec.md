## ADDED Requirements

### Requirement: A signalled Git leaves patch admission unknown

Patch admission and index prewrite SHALL read an exit as an answer only from a Git process that
ended by itself. When Git ends by a signal during the patch reading, the preimage check, the
postimage observation or the index prewrite, the decision SHALL carry `git_process_signaled`
with verdict unknown, and SHALL NOT report `prewrite_patch_preimage_mismatch`,
`prewrite_patch_invalid`, `prewrite_patch_postimage_failed` or `prewrite_patch_paths_mismatch`
for it.

#### Scenario: A signalled preimage check does not refuse the patch as a mismatch

- **WHEN** the preimage check runs a Git that ends by a signal
- **THEN** the admission carries `git_process_signaled` with verdict unknown and does not report
  `prewrite_patch_preimage_mismatch`

#### Scenario: A signalled postimage observation does not read as a failed patch

- **WHEN** Git ends by a signal while the postimage workspace is observed
- **THEN** the decision carries `git_process_signaled` with verdict unknown and is not reported
  as `prewrite_patch_postimage_failed`

#### Scenario: A signalled index prewrite leaves the real index and HEAD untouched

- **WHEN** Git ends by a signal during the index prewrite
- **THEN** the decision carries `git_process_signaled` with verdict unknown and the repository's
  index and HEAD are unchanged

#### Scenario: An ordinary exit status still refuses as before

- **WHEN** Git exits with status 1 for a patch whose preimage does not match
- **THEN** patch admission reports `prewrite_patch_preimage_mismatch` as before
