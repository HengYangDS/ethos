# Design

## Context

See the [proposal](proposal.md). Read at the lane base `14ab73dda`:

- `_parameter` (`src/ethos/surface/cli/catalog.py:72-86`) builds each request field as a Cyclopts
  parameter with `Parameter(help=..., allow_leading_hyphen=...)`; a tuple-typed keyword field
  (`FormatRequest.paths`) therefore takes one value per option occurrence, and a second bare word
  is refused as `Unused Tokens`. The tuple positional (`positionals=("paths",)`) already takes the
  rest.
- `_invocation_shape` (`src/ethos/repository/policy/references/commands.py:389-404`) returns
  `True` when any argument starts with `-`, and treats an operand with `/` as a path when the
  source does not end in sentence punctuation. A spaced prose hyphen (`now - 17 days`) is read as
  an option, and a quoted phrase with a slash (`"Tiered store : path : /cold/dnode1, …"`) as a
  path operand.
- `_execution_violation` (`src/ethos/repository/registry/docs/decisions.py:135-152`) flags a code
  span when `command_invocation(content) is not False`, so an unresolved (`None`) code span is
  refused, while a prose line is flagged only when `command_invocation(line) is True`.

## Goals / Non-Goals

Goals:

- One rule for tuple options: one occurrence takes every following value up to the next option.
- `docs_decision_execution_content` refuses only a confident invocation; unresolved ambiguity is
  neither refused nor treated as clean.

Non-Goals:

- Changing `command_invocation`'s vocabulary, prompt or wrapper rules, or its `True` for a real
  command with a real option (`git status --short`, `node tools/check.mjs`).
- Adding an official amend or reset path (proposal, out of scope).
- Changing the docs index ceiling or the archive `pending_verification` result.

## Decisions

**D1. Tuple fields consume several values.** `_parameter` sets `consume_multiple=True` when the
field annotation's origin is `tuple`. Cyclopts keeps repeated occurrences (`--paths a --paths b`)
working and adds `--paths a b`. Only `attestation record` pairs a tuple keyword option with a
positional; the positional comes first (`ethos attestation record <input_path> --evidence a b`),
so a trailing positional is not swallowed. The alternative, a flag only on `paths`, would leave
`--ref`, `--gate` and the other tuple options with the opposite rule.

**D2. An option is shaped like an option.** A helper classifies a token: `-x`, `--name` or
`--name=value` (a letter after the dashes, an optional attached value) is a confident option;
any other leading-hyphen token, a bare `-`, `--` or `-<digit>` included, is ambiguous and
returns `None`; anything else is not an option. An ambiguous token makes `_invocation_shape`
return `None` unless a confident option or wrapper already decided `True`. `--` stays ambiguous
because a spaced double dash is common prose (`The change -- documented below -- is safe.`).

**D3. A path operand has no whitespace.** The path rule (operand starts with `/`, `./`, `../`,
`$` or contains `/`) applies only to a token without whitespace: a quoted phrase with spaces is
prose, not a path. A token with whitespace falls to the existing sentence-punctuation rule,
which returns `None` or `False`.

**D4. Code spans follow prose.** `_execution_violation` flags an inline code span only when
`command_invocation(content) is True`, the same threshold as a prose line.

## Risks / Trade-offs

- A prose line that is a real command with a path operand and no option (`cat /etc/passwd`) is
  still refused; only a quoted phrase with spaces, a bare hyphen or a negative number stops being
  one. This is the confident side of the requirement, not a loosening of real commands.
- `consume_multiple` on every tuple option lets `--evidence a b` follow an option that used to
  take one value; a caller passing one value sees no change.

## Migration Plan

One lane: the three code changes, their tests and the two closed defect entries, then the normal
landing after the beta.3 release freeze is lifted. Rollback is the revert of the commit.

## Open Questions

None.
