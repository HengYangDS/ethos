# Design

## Context

The entry records one behavior: the full proof's install smoke admits only an installed, relocatable
Python image source, so a lane venv built on a macOS framework build, such as Homebrew's, fails that
gate late, and the refusal names the hook runtime source rather than the venv's interpreter.
Nothing in the product reads `defects/`; the entry exists for the person who builds a lane's
environment and for whichever Change supplies that environment.

## Goals / Non-Goals

**Goals:** one entry in the YAML front matter form that names the refusing check, what a person
sees, the reproduction and the workaround; a `since` that resolves to the release that introduced
the check; a changelog line.

**Non-Goals:** the repair (choosing an admitted interpreter when a lane's environment is built, or
making the refusal name the venv's base), and any gate, test or shipped file reading `defects/`.

## Decisions

- **`since` is the first tag containing the check's commit**, `v0.2.0-alpha.5` (`7afcae125`), not
  the release in which the loss was met; the existing entries state the field the same way.
- **The entry names the check, not `uv`.** `uv sync` resolves the first interpreter on `PATH`, as
  documented. What must not surprise is the gate's admission rule and its late, indirect refusal.
- **No spec delta.** No requirement or shipped behavior changes, and the Change sets `skip_specs`.

## Risks / Trade-offs

- The text could be read as blaming Homebrew. It names the layout the check needs and how to give it
  one; Homebrew's build is one the gate cannot copy.
