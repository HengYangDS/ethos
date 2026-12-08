## MODIFIED Requirements

### Requirement: Merge continuation binds exact native state

ETHOS SHALL offer merge continuation through its existing refresh boundary,
selecting the fresh candidate ref by default. Once native Git records a pending
merge, continuation SHALL bind its selected immutable parent and exact Lane ref,
index, content, runtime and holder generation, and SHALL preserve both parents
and declared commit policy without coupling to later candidate movement.
Subsequent candidate integration SHALL independently observe and CAS its target.

#### Scenario: Explicit merge source is selected

- **WHEN** merge source selection names a source explicitly
- **THEN** only an existing full Work Lane ref, or the accepted branch's tracking ref of a declared
  publication peer, is accepted, its source head is bound in the preview and effect assertion, and
  rebase or a changed source selection is rejected
- **AND** for a pending merge the selected source contains its recorded parent
  without replacing that immutable parent

#### Scenario: Continuation derives its authoring scope

- **WHEN** continuation computes what the resolution authored
- **THEN** the scope is the staged tree's native diff against the original
  parents' Git three-way composition, reconstructed without modifying the
  source index, worktree or refs
- **AND** existing contributions remain distinct from newly authored resolution
- **AND** complete staged admission and official Change validation remain
  required, and native import or composition grants no ownership of incoming
  Change progress

#### Scenario: Incoming Change identities are invalid

- **WHEN** native source extraction finds an invalid active Change identity
- **THEN** it validates identities once through the canonical identifier owner
  and the observation is unavailable regardless of the authored path set

#### Scenario: Pending merge is unresolved

- **WHEN** a Work Lane contains a native merge with unmerged index stages
- **THEN** status identifies that operation and its conflict paths
- **AND** it does not prescribe a new rebase or claim readiness to integrate.

#### Scenario: Resolved merge advances the lane

- **WHEN** the current owner accepts an exact resolved index and unchanged parents
- **THEN** the common commit and CAS owners create and admit the two-parent result
- **AND** proof and candidate integration remain separate subsequent obligations.

#### Scenario: Coordinates or authority change

- **WHEN** runtime, holder generation, Lane ref, pending parent, index or working
  content no longer matches the preview
- **THEN** apply rejects before changing the lane ref or merge projection.

#### Scenario: Explicit intent coexists with an unchanged incoming Change

- **WHEN** continuation selects the local Change and the index retains the
  incoming Change's exact bytes and modes
- **THEN** authoring scope excludes those unchanged imports without rewriting them
- **AND** complete staged admission and official validation remain required
- **AND** a changed incoming task state remains refused.

#### Scenario: Both parents already contributed to another Change

- **WHEN** the index preserves the original parents' native composition of that
  Change's bytes and modes
- **THEN** continuation preserves both contributions without assigning their
  earlier authoring to the selected local Change
- **AND** a new resolution outside the selected Change remains refused.

#### Scenario: Candidate advances while the pending merge is resolved

- **WHEN** the candidate ref advances before continuation preview or apply
- **THEN** continuation preserves the recorded pending parent and resolved tree
- **AND** it updates only the Lane ref under its exact original-head CAS
- **AND** the newer candidate ref and its worktree remain unchanged.

#### Scenario: Existing peer contribution is selected explicitly

- **WHEN** merge strategy selects a full Work Lane ref containing the pending parent
- **THEN** preview and effect bind that source ref's exact current head
- **AND** continuation preserves the original parents and resolved index
- **AND** candidate and protected refs remain unchanged.

#### Scenario: Explicit source is invalid or changes after preview

- **WHEN** the source is missing, malformed, protected, unrelated to the pending
  parent, requested with rebase, or moves after preview
- **THEN** the existing public boundary refuses before the lane effect
- **AND** it preserves HEAD, native merge metadata and staged content.

#### Scenario: Incoming Change identity is invalid

- **WHEN** the incoming tree contains an invalid active Change identity
- **THEN** continuation reports that incoming Change observation is unavailable
- **AND** empty or unrelated authored paths do not conceal or change that refusal.

#### Scenario: Continuation acknowledgement is lost

- **WHEN** the exact Lane effect completed but acknowledgement or projection
  cleanup was interrupted
- **THEN** native recovery recognizes that original effect without repeating CAS
- **AND** unrelated candidate progress does not invalidate that recovery.

## ADDED Requirements

### Requirement: A merge takes history that a declared publication peer accepted

ETHOS SHALL let a Work Lane merge the accepted branch of a declared publication peer as the
checkout last observed it, when the publication declaration that the Lane's head holds before the
merge reads and has no gap in that commit and the checkout configures that peer's Git remote. A
merge continuation SHALL NOT count as introduced any commit that such a branch already holds, and
SHALL judge every other commit that the merge brings as an introduced commit.

#### Scenario: The merged branch holds a commit without a trusted signature

- **WHEN** a Work Lane merges such a branch that holds a commit without a trusted signature
- **THEN** the continuation admits the merge, keeps both parents and signs the merge commit
- **AND** the publication peer's tracking ref, the candidate ref and the protected refs are
  unchanged

#### Scenario: A merge from another source brings a commit without a trusted signature

- **WHEN** a merge from a Work Lane ref brings a commit without a trusted signature
- **THEN** the continuation does not refuse for that commit when such a branch already holds it
- **AND** otherwise the continuation refuses, names the commit and leaves the Lane ref unchanged

#### Scenario: A tracking ref is not such a branch

- **WHEN** the named source is a tracking ref of an undeclared remote, of another branch of a
  declared publication peer, or of a peer whose remote the checkout does not configure, or is any
  tracking ref while the publication declaration that the Lane's head holds does not read or has a
  gap in that commit
- **THEN** the source is refused before any effect

#### Scenario: That history is judged for a branch that lacks it

- **WHEN** a head that holds commits which one publication peer's accepted branch holds is judged
  for another peer whose accepted branch lacks them, or for any peer's release branch that lacks
  them
- **THEN** that judgement counts those commits as introduced

#### Scenario: The merged history changes the declaration or a file that it names

- **WHEN** a merge brings a commit without a trusted signature that no such branch holds, and the
  history that it brings changes the publication declaration, or a file that the declaration
  names, so that a branch which holds that commit would be such a branch
- **THEN** the continuation judges by the commit that was the Lane's head before the merge,
  refuses, names the commit and leaves the Lane ref unchanged
