## MODIFIED Requirements

### Requirement: Release tags preserve native product version authority

ETHOS SHALL create the committed version's signed annotated tag through the existing Git effect;
the release request SHALL NOT name the tag. Independent release may advance its declared branch;
an accepted mirror SHALL already be aligned and remain an assertion. Malformed, conflicting or
untrusted inputs SHALL block. An existing package version SHALL NOT require a parallel VERSION
carrier.

#### Scenario: Native package version owns release

- **WHEN** package.json is the unambiguous committed version owner
- **THEN** the tag matches that version and peels to accepted
- **AND** its signature passes current protected trust verification
- **AND** release changes and the new tag use one native transaction

#### Scenario: Release derives its tag from the committed version

- **WHEN** an authorized release request is made
- **THEN** the created tag is the version's declared release form, `v` followed by the committed
  version, and the declared release pattern admits it
- **AND** the changelog of the released head names that version, or the release blocks
- **AND** a head with no committed version source blocks before any effect
- **AND** a base release derives its tag the same way, so no base release exists without one

#### Scenario: A release request that names a tag is refused

- **WHEN** an authorized release request passes the removed tag option
- **THEN** the request is refused before any effect, and neither release nor tag ref changes

#### Scenario: Tag or version conflicts

- **WHEN** a tag of the derived name already names another object or lacks a trusted signature, or
  the source is divergent or lacks a trusted signature
- **THEN** neither release nor tag ref changes

#### Scenario: Accepted mirror creates a release tag

- **WHEN** accepted closeout has aligned the protected branches and the request names that exact
  accepted object for both coordinates
- **THEN** the release owner creates the version's derived tag, while asserting both branch
  objects
- **AND** a misaligned mirror is directed to accepted closeout without effects
- **AND** a release-tag hook lacking executor intent selects the exact release preview

#### Scenario: Aligned release has no requested change

- **WHEN** the exact release branch already equals accepted and the version's tag already exists at
  that head
- **THEN** validation succeeds without a ref update or new effect Attestation
- **AND** the preview and the apply both report the state `unchanged`
- **AND** neither reports a continuation that applies this same selection again, so a reader is not
  told that content was released
- **AND** the held request's existing effect Attestation is reported when it remains stored
- **AND** an aligned release whose version tag does not yet exist creates that tag, reporting
  `ready_to_release` before the effect and `released` after it
- **AND** a selection whose version tag does not yet exist, or whose release ref does not already
  equal accepted, still reports `ready_to_release` before the effect and `released` after it

#### Scenario: Interrupted or repeated release

- **WHEN** release resumes after an observed or unknown effect in either mirror mode
- **THEN** ETHOS observes exact refs and evidence before replay
- **AND** an accepted tag object is reused without resigning
- **AND** compensation reverses only changed refs and retains branch assertions
- **AND** pending linked worktree synchronization remains explicit
- **AND** a stored request whose effect has no Attestation yet applies again, so recovery records it
- **AND** a repeat whose release ref and version tag already hold the release reports `unchanged`
  and applies nothing

#### Scenario: The tagger address is empty

- **WHEN** release would create a new version tag while the effective committer email is empty
- **THEN** it refuses with `release_tag_tagger_identity_unavailable` before signing
- **AND** neither release nor tag ref changes
