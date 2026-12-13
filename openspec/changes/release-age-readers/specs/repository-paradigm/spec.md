## ADDED Requirements

### Requirement: Each resolver in use holds the repository's release age

A repository's release age SHALL be its Mise configuration's `minimum_release_age`, written as
whole hours, or the paradigm's default where it writes none. The audit SHALL report, as a reporting
obligation, each resolver the repository uses whose own setting does not hold that age where the
resolver reads it, and a carrier it cannot read. A repository that declares zero hours SHALL owe no
other line.

#### Scenario: A resolver holds another age

- **WHEN** a repository tracks a uv lock and its uv setting holds an age other than the
  repository's
- **THEN** the audit reports the setting with the age it should hold, and the verdict does not
  change

#### Scenario: A resolver's settings file is present and untracked

- **WHEN** the file a resolver reads its age from is present in the working tree and not tracked
- **THEN** the audit names the file to be tracked, and no reader shows or edits its text

#### Scenario: A value in another form

- **WHEN** a resolver's setting holds the age in a form other than the one the paradigm compares
- **THEN** the audit reports the setting without a value, and no repair overwrites it

#### Scenario: A repository declares a wait for ETHOS's own release

- **WHEN** a binding declares `supply.ethos_release_age_seconds` above 0
- **THEN** the paradigm report shows the value, the audit reports as a reporting obligation that
  the value is shown and holds no release of ETHOS, and the verdict does not change

### Requirement: A resolver's native exemption list is admitted and shown

An entry of a resolver's own exemption list, written in the repository's tracked configuration,
SHALL be no gap. The paradigm report SHALL show those entries by resolver, read where the age is
compared, and the paradigm SHALL hold no entry of its own.

#### Scenario: A uv exemption is written

- **WHEN** a repository's uv settings exempt one package from the age
- **THEN** the report shows that entry under uv, and the verdict and the gaps do not change

#### Scenario: The Mise configuration cannot be read

- **WHEN** the repository's Mise configuration is present and not tracked, or does not parse
- **THEN** the report shows no exemption of any resolver

### Requirement: A reporting obligation's repair is planned on request

`ethos lane repair-paradigm --fill <obligation>` SHALL add to the plan the repair that a reporting
obligation offers only on request, and the next action SHALL repeat the request. Without it the
command SHALL plan none of those repairs. A request that names an obligation offering none SHALL
block before any plan.

#### Scenario: The release age is filled on request

- **WHEN** a repository's uv setting holds no age and the command runs with `--fill release-age`
- **THEN** the plan writes the setting, names uv's relock as its follow-up, and its next action
  carries `--fill release-age`

#### Scenario: The fill is not asked for

- **WHEN** the same repository runs the command without `--fill`
- **THEN** the plan holds no release-age edit and the gap stays reported

#### Scenario: An obligation offers no repair on request

- **WHEN** the command runs with `--fill` naming an obligation that offers none
- **THEN** it blocks with the obligation named, and writes nothing

## MODIFIED Requirements

### Requirement: Tunable values are declared parameters

Every value ETHOS applies that a repository may change SHALL be declared once in the paradigm with
its default, unit and bound. A binding MAY declare its own value in `rules.toml`
`[paradigm.<group>]`: a lower value applies, and a higher one within the bound with a reason in
`[paradigm.<group>.reasons]`; a floor row applies only higher values, without a reason. Any other
declaration SHALL be a gap that leaves the default in force. Product code SHALL read each value
through the declaration.

#### Scenario: A repository needs a longer gate budget

- **WHEN** a binding declares `timeout.gate_seconds = 1200` with a reason
- **THEN** each of the repository's gates without its own timeout runs under 1,200 seconds
- **AND** its proofs list that value with the reason.

#### Scenario: A higher value has no reason or exceeds the bound

- **WHEN** a binding declares a higher `timeout` value without a reason, or one beyond its bound
- **THEN** the paradigm reports the declaration and the default stays in force.

#### Scenario: A lower value

- **WHEN** a binding declares a lower `timeout.git_seconds`
- **THEN** it applies without a reason.

#### Scenario: Product code restates a timeout

- **WHEN** product code binds a numeric literal to a wait, as a timeout argument or a duration
  constant
- **THEN** ETHOS's architecture check reports the file and line.

#### Scenario: A retention floor

- **WHEN** a binding declares a higher `retention.record_seconds` without a reason, or a lower one
- **THEN** the higher value applies, and the lower one is a gap that leaves the default in force

#### Scenario: A floor row starts at 0

- **WHEN** the paradigm declares a parameter row with a default of 0
- **THEN** a floor row reads 0 as no floor, and any other row's declaration is refused, since every
  other default is positive

#### Scenario: ETHOS's own release waits for nothing by default

- **WHEN** a binding declares no `supply.ethos_release_age_seconds`
- **THEN** the value resolves to 0, and `ethos lane repair-paradigm` shows it.
