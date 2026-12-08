## MODIFIED Requirements

### Requirement: Remote publication observations preserve epistemic state

The existing remote-publication effect adapter SHALL be the sole owner of bounded live remote-ref
observation, of exact refs and of namespaces. It SHALL preserve whether a target ref is present,
absent, unavailable, or not observed because an earlier publication precondition failed, and a
failure report SHALL carry no stderr. Public CLI and Git hooks SHALL consume only complete
observations and SHALL NOT recreate availability, ancestry, or object-identity judgments from
missing coordinates.

#### Scenario: exact publication uses the target observer

- **WHEN** `ethos publish --ref <full-ref> --probe-remote` evaluates declared peers
- **THEN** the remote-effect adapter SHALL perform one bounded observation for each exact peer/ref
  target
- **AND** remote-tracking state or general reachability SHALL NOT substitute for that exact ref
  fact.

#### Scenario: publication fails before remote observation

- **WHEN** source trust, source identity, or another pre-observation publication precondition fails
- **THEN** publication SHALL return a structured non-passing result with that exact upstream gap
- **AND** it SHALL NOT index, synthesize, or report a remote object OID.

#### Scenario: a required remote fact is unavailable

- **WHEN** an exact target observation times out, cannot start, or exits without a valid ref result
- **THEN** publication SHALL return verdict `unknown` with the exact peer/ref missing fact, command
  boundary, cwd, exit or timeout state and number of reads, and no stderr
- **AND** it SHALL NOT report the ref as absent, divergent, or non-fast-forward.

#### Scenario: a divergent remote ref is observed

- **WHEN** a successful observation returns an existing OID that is neither the desired OID nor an
  admitted fast-forward predecessor
- **THEN** publication SHALL return verdict `block` with the observed OID and target-drift reason
- **AND** no remote mutation SHALL occur.

#### Scenario: apply re-observes the exact request

- **WHEN** a valid publication request is applied
- **THEN** every target SHALL be re-observed through the same bounded observer before the first
  effect and after its peer-local exact CAS
- **AND** unavailable post-observation SHALL not be reported as successful publication.

#### Scenario: A namespace is listed through the same observer

- **WHEN** a rebuild, proposal absorption or the push check lists a peer's namespace or reads its
  advertisement
- **THEN** it reads through the same bounded observer, the review namespaces named as the
  publication retirement owner names them
- **AND** a failed listing reports the peer and its fixed gap, and no stderr

#### Scenario: A read that exits non-zero is read again within the bound

- **WHEN** a peer read exits non-zero and a later read inside the declared Git bound succeeds
- **THEN** the observation SHALL read the peer again after a pause while the pause fits inside the
  bound, and the later read SHALL be the observation on which publication proceeds
- **AND** a peer that refuses until the bound ends SHALL be reported unavailable with its last
  non-zero exit and the number of reads, no later than the Git bound; a further read that the bound
  ends SHALL NOT replace that exit
- **AND** a read that times out, cannot start or returns a malformed advertisement SHALL NOT be
  read again.
