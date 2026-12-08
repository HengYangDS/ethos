## ADDED Requirements

### Requirement: An empty specs-root placeholder can be removed on its own

ETHOS SHALL admit the exact removal of one empty regular file that the native
root audit rejects in the canonical spec root, when it is the patch's only
path, under the same Work Lane and selected Change conditions as a supporting
template relocation.

#### Scenario: A placeholder blocks its own removal

- **WHEN** the root audit rejects an empty regular member of the canonical spec root
  and the owned Work Lane supplies a patch that only removes it
- **THEN** prewrite admits that removal and names the gap it removes
- **AND** ordinary writes stay blocked until the member is removed

#### Scenario: A removal that carries anything else is not this repair

- **WHEN** the member has content or the patch changes another path
- **THEN** it does not acquire this admission
