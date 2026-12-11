## ADDED Requirements

### Requirement: A reviewed-content receipt binds the index by its staged content

A reviewed-content abandonment receipt SHALL bind the external Git index by the content it
holds: the staged listing of every path's mode, object id and stage number. It SHALL NOT bind
the index file's inode, size, modification time, change time or byte digest, which Git rewrites
without a change to that listing. Admission SHALL still refuse removal when a process the
observer can inspect holds the index open, and when the index's staged content differs from the
reviewed content.

#### Scenario: A refresh of the index stat cache does not refuse

- **WHEN** a read-only command rewrites the index file after a receipt is derived, and its
  staged listing is unchanged
- **THEN** applying the receipt removes the reviewed worktree and does not refuse for drift

#### Scenario: A change to staged content still refuses

- **WHEN** a staged path, its mode, its object id or its stage number differs from the reviewed
  listing, or an entry was staged or unstaged
- **THEN** applying the receipt refuses with `retirement_content_drift`
- **AND** nothing is removed and the next action is a fresh content review

#### Scenario: A process holding the index still blocks removal

- **WHEN** an inspected process holds the index file open at the admission's observation
- **THEN** removal refuses with `retirement_content_in_use`
- **AND** the refusal names the observation the admission recorded

#### Scenario: A receipt written before this requirement keeps its file binding

- **WHEN** a receipt's index node records an exact identity and a file digest instead of a
  staged listing
- **THEN** verification applies that binding exactly as it did before this requirement
- **AND** no stored receipt is rewritten or becomes unreadable

#### Scenario: The index is still the reviewed file and owner

- **WHEN** the path a receipt names for the index is a symlink, not a regular file, or owned by
  another user
- **THEN** admission refuses with `retirement_index_unsafe` or `retirement_content_owner_mismatch`
