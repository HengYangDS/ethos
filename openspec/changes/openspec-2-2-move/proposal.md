# Proposal

## Why

OpenSpec 2.2.0 is the newest stable release of ETHOS's intent carrier. On 2026-11-29 the owner asked
for it in ETHOS and every governed repository. Authors already write with 2.2.0 while ETHOS judges
with its embedded 2.0.0, so the two disagree on what a valid Change is: 2.2.0 refuses a MODIFIED
requirement that grows past 500 characters at `openspec validate --strict`, which 2.0.0 refuses only
after the archive.

2.1 dropped the per-skill `keep` lines of `.agents/skills/.openspec-target` and the function
`readKeptSharedSkills` that ETHOS's configuration bridge loads, so the bridge fails to load under
2.1 and later.

## What Changes

- The embedded OpenSpec CLI moves from 2.0.0 to 2.2.0 in `package.json` and the npm lock, which adds
  eight packages (licences MIT, ISC and BlueOak-1.0.0; no install script).
- The configuration bridge stops loading `readKeptSharedSkills`: with a tool list in OpenSpec's
  record, every skill name OpenSpec ships is OpenSpec's.
- The two acceptances of the dependency audit, which bind the lock's hash, are rebound to the moved
  lock with the same expiry, on the owner's word of 2026-11-29.
- The CI supply image is rebuilt from the moved lock and bound.
- A Change whose MODIFIED requirement grows past 500 characters, which the full proof already
  refused at archive readiness, is refused by OpenSpec's own validation, so `ethos status` names it
  before the proof.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `assistant-projections`: MODIFIED `Skill portfolio validation`, whose scenario for the packages
  that OpenSpec's record owns no longer names a package the record keeps, and states what the code
  already routes: the skills OpenSpec ships, under a record that names a tool OpenSpec knows, when
  `.agents/skills` is the Skills root.

## Impact

- `package.json`, `package-lock.json`, the OpenSpec configuration bridge, two tests, the dependency
  audit policy, the CI supply image digest in `.config/ci/pipeline.cue` and the Unreleased entry.
- No tree that passes the full proof of 0.2.0-beta.12 is refused: the longer requirement it now
  refuses earlier was refused by that proof already, and no governed checkout on this host has a
  record with `keep` lines.
- Governed repositories take OpenSpec 2.2.0 with their next ETHOS pin bump; those that declare their
  own `@fission-ai/openspec` move it in their own Changes.
