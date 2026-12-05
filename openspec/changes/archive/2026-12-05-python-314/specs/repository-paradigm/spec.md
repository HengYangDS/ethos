## MODIFIED Requirements

### Requirement: Configured formatters share one width

Every configured formatter SHALL use a line width of 100, including Prettier, Taplo and Ruff. A
repository that configures Ruff SHALL declare its own `target-version` in its Ruff carrier. The
format check SHALL render a repository's Python at that target, and at the paradigm's declared
default where the repository declares none. The target of the shipped settings, which is ETHOS's
own, SHALL decide no other repository's layout.

#### Scenario: A formatter keeps its default width

- **WHEN** a repository's Ruff configuration sets or defaults to a line length of 88
- **THEN** the paradigm reports a non-common formatter width.

#### Scenario: A repository's Ruff target decides its Python layout

- **WHEN** a repository's Ruff carrier declares `target-version = "py314"` and a file holds
  `except (ValueError, TypeError):`
- **THEN** the format check renders it as `except ValueError, TypeError:`, the form Ruff writes from
  Python 3.14 on.

#### Scenario: A target below the shipped one keeps its layout

- **WHEN** a repository's Ruff carrier declares `target-version = "py312"` and a file holds
  `except (ValueError, TypeError):`
- **THEN** the format check keeps that form, although the shipped settings target Python 3.14

#### Scenario: A repository declares no target

- **WHEN** a repository's Ruff carrier declares no `target-version`, or the repository has no Ruff
  carrier, and a file holds `except (ValueError, TypeError):`
- **THEN** the format check keeps that form, the layout of the paradigm's declared default
