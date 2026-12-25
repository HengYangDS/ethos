## ADDED Requirements

### Requirement: Python repositories declare one accepted version range

A governed repository, ETHOS included, that declares `project.requires-python` SHALL use
`>=3.12,<3.15` or `>=3.14,<3.15`, ignoring whitespace around operators and the comma
(PEP 440). Any other form is a gap the paradigm reports. A Python repository without
`requires-python` is reported by the ecosystem module requirement below.

#### Scenario: A repository declares an accepted range

- **WHEN** a repository's `pyproject.toml` declares `requires-python = ">=3.14,<3.15"` and its Ruff carrier declares `target-version = "py314"`
- **THEN** the paradigm reports no gap for either.

#### Scenario: A repository declares an upper bound of 3.12 or no upper bound

- **WHEN** a repository's `pyproject.toml` declares `requires-python = ">=3.14"` or `requires-python = ">=3.12,<3.14"`
- **THEN** the paradigm reports the Python version range as not one of the accepted forms.

#### Scenario: A repository uses Python without declaring requires-python

- **WHEN** a repository tracks a Python project without a `project.requires-python` declaration
- **THEN** the existing ecosystem module requirement reports the missing Python lower bound, and no second gap is reported for the accepted range.

## MODIFIED Requirements

### Requirement: Ecosystem modules lock their manifests

A repository that tracks `pyproject.toml` SHALL lock it with `uv.lock` and SHALL declare its Python
version constraint as one of the two accepted ranges of the Python version range requirement
(`>=3.12,<3.15` or `>=3.14,<3.15`). A repository that declares
npm dependencies SHALL lock them with `package-lock.json`, and a repository whose `go.mod` requires
modules SHALL track `go.sum`. Tool and runtime versions remain repository-owned under the version
policy.

#### Scenario: A Python manifest is unlocked

- **WHEN** a repository tracks `pyproject.toml` without `uv.lock`
- **THEN** the paradigm reports an unlocked Python module.

#### Scenario: A manifest without dependencies

- **WHEN** a repository's `package.json` declares only scripts, or its `go.mod` requires no modules
- **THEN** no lock is required for that module.

#### Scenario: A repository declares its own Python version

- **WHEN** a repository's `pyproject.toml` declares `requires-python = ">=3.14,<3.15"` and its Ruff
  carrier declares `target-version = "py314"`
- **THEN** the paradigm reports no gap for either.
