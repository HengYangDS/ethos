## ADDED Requirements

### Requirement: A running full proof stops when its lane can no longer land

While the gates of a full proof of a Work Lane run, ETHOS SHALL ask again whether the lane's head
still contains its candidate. When it no longer does, the proof SHALL end its running gates, SHALL
start no other gate, SHALL record no proof Attestation, SHALL release the repository's proof slot
and its host place, and SHALL report `candidate_base_stale`. A proof of any other checkout SHALL
NOT be ended this way.

#### Scenario: Another lane lands while a gate runs

- **WHEN** `candidate/dev` moves past a lane's head while a gate of its full proof runs
- **THEN** the proof ends that gate and reports `candidate_base_stale`
- **AND** it records no proof Attestation and holds neither the proof slot nor a host place

#### Scenario: The candidate stays where it was

- **WHEN** the candidate does not move while a full proof runs
- **THEN** every planned gate runs once and the proof is judged by their results
