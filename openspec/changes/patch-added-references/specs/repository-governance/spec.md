## MODIFIED Requirements

### Requirement: Patch admission reports every refused reference

Patch admission SHALL report every product reference of a patch that its baseline does not own, in
stable order, so that one admission names every declaration the repository lacks. A reference that a
documentation page, or the source of a moved page, showed at the baseline is not the patch's unless
a line that the patch writes names it.

#### Scenario: A patch consumes two unowned references

- **WHEN** a patch adds two references that no baseline owner admits
- **THEN** the admission names both refusals
- **AND** the first one remains its reason

#### Scenario: A patched page already showed an unowned reference

- **WHEN** a patch changes one line of a page that showed an unowned reference at the baseline
- **AND** no line that the patch writes names the reference
- **THEN** the admission does not refuse that reference
- **AND** an adopter's full proof still lists it as a latent gap

#### Scenario: A patch edits the line that shows the reference

- **WHEN** a patch rewrites the line of a page that names an unowned reference
- **THEN** the admission refuses it, also when the baseline held it

#### Scenario: A patch brings an old reference to another page

- **WHEN** a patch adds to one page an unowned reference that only another page showed
- **THEN** the admission refuses it

#### Scenario: A patch touches a pipeline that runs an unowned tool

- **WHEN** a patch changes a pipeline, a script or a module that names an unowned reference
- **THEN** the admission refuses that reference, also when the baseline held it
