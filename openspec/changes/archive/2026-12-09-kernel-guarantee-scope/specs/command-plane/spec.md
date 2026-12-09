## MODIFIED Requirements

### Requirement: Structural compilation does not certify interpretation

ETHOS SHALL distinguish source preservation and structural compilation from
acceptance of an interpretation, sufficient verification, admitted effects and
achieved user outcomes. The repository handoff procedure SHALL require relevant
source constraints to be retained, explicitly excluded by an authorized decision
or marked unresolved before claiming intent alignment; that procedure is an agent method
that the kernel neither enforces nor attests.

#### Scenario: The zero-winner requirement is mistranslated

- **WHEN** the source permits all candidates to be dropped with useful results preserved
- **AND** a candidate interpretation requires exactly one winner
- **THEN** both original constraint and candidate interpretation remain available for review
- **AND** successful parsing or compilation does not certify that interpretation
- **AND** an Agent following the handoff procedure rejects the added winner obligation

#### Scenario: Cooperation and dropping do not imply destruction

- **WHEN** compatible contributions are combined or no competing candidate is selected
- **THEN** the accepted intent may select multiple cooperative contributions or zero competing
  winners
- **AND** dropping integration does not authorize loss of useful conclusions or unique results
