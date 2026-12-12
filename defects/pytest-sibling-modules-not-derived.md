---
title: >-
  Write admission refuses a test's bare import of a module beside it that pytest's default import
  mode makes importable
state: "open"
since: "v0.2.0-alpha.21"
workaround: >-
  Name each module that a test imports by its bare name under `known_first_party` in the
  repository's `python-import-policy` declaration.
---

When a test directory holds no `__init__.py`, pytest's default import mode, `prepend`, puts that
directory on `sys.path`, and a test imports a helper beside it, or another test module, by its bare
name. Write admission derives a repository's first-party names from its tree: for each Python file
it takes the first path segment, the module's top-level name and its top-level package. A module in
a directory without `__init__.py` yields none of these under its own name, so `ethos lane prewrite`
refuses the import with `product_reference_not_admitted_at_baseline:import:<name>` unless the
repository declares the name. One governed repository's session reported a refusal on 2026-12-12
and counted 32 such modules, test modules among them, where it had declared 10.

The derivation took this form in `7aba409a1`, first released in v0.2.0-alpha.21. The form before
it did not name such a module either, and when the refusal first reached these imports was not
read, so the entry names that release. The names follow from the test tree's layout and pytest's
import mode, so the repair derives them instead of asking a repository to keep a list.
