## MODIFIED Requirements

### Requirement: Continuous intent preserves bounded Changes

Recovery SHALL preserve each distinct obligation within its source boundary and
classify it as accepted, superseded, pending verification or rejected. Accepted
items SHALL map to one current owner, acceptance boundary and proof path; other
outcomes SHALL retain reasons in the governing Change. Conversations, summaries,
temporary files and generated classifications SHALL NOT become authority.
The kernel neither enforces nor attests this rule; rules and OpenSpec records carry it.

#### Scenario: Current and predecessor tasks are recovered

- **WHEN** a bounded recovery includes a current ETHOS task and its confirmed
  predecessor lineage
- **THEN** distinct semantic obligations from both sources SHALL be adjudicated
  against the same current product model
- **AND** neither task transcript nor an agent-generated summary SHALL become a
  current repository truth store

#### Scenario: Several agents provide concurrent feedback

- **WHEN** their inputs are independent
- **THEN** every distinct semantic obligation SHALL remain represented in the
  bounded recovery
- **AND** selections MAY feed disjoint future official OpenSpec Changes without
  creating a mutable feedback queue

#### Scenario: Accepted meaning reaches its final owner

- **WHEN** a recovered obligation is accepted
- **THEN** current product meaning SHALL be placed in the Product Design
  Contract, unfinished dependency order and exit evidence in the Terminal
  Governance Product Design, executable behavior in its native source, schema,
  rule, or test owner, and only irreducible cross-Change rationale in a Decision
  Record
- **AND** the official recovery Change SHALL record the migration and its proof
  without becoming the active product model after archive

#### Scenario: Recovery encounters an unresolved contradiction

- **WHEN** two current obligations cannot be reconciled without changing the
  product model or the available evidence cannot establish the governing fact
- **THEN** the item SHALL remain pending verification or SHALL raise a model gap
- **AND** no guessed resolution SHALL authorize implementation or deletion

### Requirement: Feedback interpretation preserves source authority

Direct human guidance SHALL remain design input. Later explicit guidance
supersedes earlier guidance only on the same subject. Delegated fact, inference
and remedy SHALL be evaluated separately; rejecting a model does not invalidate
its observation. Repository history SHALL prove implementation, not human intent.
The kernel neither enforces nor attests this rule; rules and OpenSpec records carry it.

#### Scenario: Delegated feedback mixes evidence and remedy

- **WHEN** an adopter or another agent reports an exact observation together
  with an inferred cause or proposed design
- **THEN** the observation, inference, and remedy SHALL be evaluated separately
- **AND** accepting the observation SHALL NOT automatically admit the proposed
  entity, state, or compatibility mechanism

### Requirement: Accepted feedback closes through demonstrated improvement

Closure SHALL preserve each accepted feedback obligation's declared source scope,
responsible owner and acceptance conditions in official OpenSpec. Closure SHALL
require a demonstrated improvement, current evidence of prior satisfaction, or
an explicitly justified supersession or rejection. Missing evidence SHALL remain
open. A note, checkbox, extra artifact or larger skill SHALL NOT establish closure.
The kernel neither enforces nor attests this rule; rules and OpenSpec records carry it.

#### Scenario: A local example expresses a global obligation

- **WHEN** accepted feedback uses one defect to require a repository-wide principle
- **THEN** a bounded repair preserves the wider obligation and its remaining gaps
- **AND** closing the example does not close unverified sibling consumers

#### Scenario: A proposed resolution contains only prose

- **WHEN** feedback requires changed behavior but the candidate supplies only a retrospective or
  unchecked claim
- **THEN** the Change that closes it still requires a proof of its execution before its archive
- **AND** neither additional headings nor task completion flags satisfy that obligation

#### Scenario: A mechanism has been changed and verified

- **WHEN** the responsible implementation or native policy changes and its distinguishing
  counterexample passes
- **THEN** evidence binds the candidate, applicable policy, environment and actual consumer
- **AND** required installation, publication or use observations remain separate conditions
- **AND** stale, contradictory or unrelated evidence cannot close the obligation

#### Scenario: A failure recurs despite an existing safeguard

- **WHEN** the same failure recurs after a claimed correction
- **THEN** closure reopens the failed safeguard's owner and examines why its prior check or guidance
  was ineffective
- **AND** the replacement removes the disproved path rather than adding another equivalent
  workaround

#### Scenario: A feedback procedure is selected during planning

- **WHEN** the current planning subject is feedback closure
- **THEN** the existing skill compiler selects repository governance and its canonical feedback rule
- **AND** package integrity and routing evidence do not claim host loading or successful agent
  behavior

#### Scenario: Feedback is already satisfied or contradicted by current facts

- **WHEN** current evidence establishes prior satisfaction or a justified rejection
- **THEN** the resolution preserves that evidence and its source scope without forcing unnecessary
  edits
- **AND** structural validation does not certify unrecorded conversation or complete intent
  understanding

### Requirement: Feedback preserves each repository's domain authority

Feedback closure for self-hosting and adopted repositories SHALL run under their
own accepted business meaning. The repository SHALL own goals,
constraints, success criteria and authorized judgments. Shared mechanisms and
capability adapters SHALL NOT replace those meanings with ETHOS-specific metrics
or imply business success from technical verification alone.
The kernel neither enforces nor attests this rule; rules and OpenSpec records carry it.

#### Scenario: Technical checks pass while a required business outcome fails

- **WHEN** a selected domain obligation has failed, missing or stale outcome evidence
- **THEN** its completion claim remains open despite green technical checks
- **AND** independently admissible source work can continue without claiming that outcome

#### Scenario: Different domains use the same protocol

- **WHEN** two adopters declare different business meanings and evidence providers
- **THEN** each is evaluated against its own accepted criteria through the shared owner
- **AND** neither acquires another repository's business policy, private context or authority

#### Scenario: A fresh authored correction follows an archived Change

- **WHEN** patch checks pass but requested paths are outside the attested archive effect's scope
- **THEN** admission remains blocked and directs the actor to fresh official intent
- **AND** it does not request another equivalent patch or expand historical write permission

### Requirement: Feedback can revise its governing model

Feedback SHALL distinguish implementation failure from inadequate methods,
governing models or problem framing. A demonstrated model gap SHALL select the
smallest sufficient Model Promotion, recompile dependent meanings, migrate
consumers and retire replaced mechanisms. Changes to goals or standards SHALL
require authorized intent alignment rather than outcome-driven relaxation.
The kernel neither enforces nor attests this rule; rules and OpenSpec records carry it.

#### Scenario: Local repairs do not resolve the contradiction

- **WHEN** valid counterexamples expose a missing distinction in the current model
- **THEN** the owning model is reconsidered before another equivalent local patch
- **AND** acceptance exercises the counterexample and preserved valid behavior after migration

#### Scenario: The feedback safeguard itself produces false closure

- **WHEN** its observations, interpretation or judgment contradict actual outcomes
- **THEN** the affected closure and safeguard are reopened for correction
- **AND** a note, new abstraction name or lower threshold cannot establish improvement

## RENAMED Requirements

- FROM: `### Requirement: Publish Falls Back To Local CI When Remote Is Unavailable`
- TO: `### Requirement: Remote unavailability keeps local readiness and claims no hosted result`
