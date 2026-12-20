# Design

## Context

See proposal.md for the nine findings. Each fix stays inside the module that owns the behavior;
no new module, interface or gap code is introduced.

## Goals / Non-Goals

**Goals:** make each rendered command parse back to the argv it denotes, make the host listing and
admission count the same tickets, make one identity reading serve both a refusal and its recovery,
and make a refused rebind report state no Lease.

**Non-Goals:** no command renderer is shared or moved; the findings that add a refusal stay for a
Change after the 0.2.0 tag.

## Decisions

- **`shlex.join` at each site, not a shared renderer.** The product already renders its other
  commands with `shlex.join` inline, and `contracts/next_step.py` classifies a command only when
  `shlex.join(shlex.split(text))` gives the text back. A shared `status_command(root)` helper was
  considered; it would cover only the `status` sites and leave the closeout, publish and start
  commands to render their own argv, so it adds a name without removing the repetition.
- **Keep the identity, derive its basis.** `CurrentAuthority` stores the `HolderIdentity` that
  `_authority_gaps` observed, and `identity_basis` becomes a property over it. Storing both the
  identity and its basis would keep two facts of one reading; passing the identity to
  `identity_step` is the parameter that step already offers.
- **State by position among held locks.** `HostQueue.admitted` counts every live ticket that
  arrived earlier, readable or not, so `entries` takes the state from the ticket's index in
  `locked()` and still lists only the tickets it can read.
- **One rule for the rebind report.** The report names `lease` only when the verdict is `pass`,
  which covers the store refusal, the value refusal and the uncertain commit in one place.
- **A stack of open expansions, not a parser.** The reader already walks quotes, escapes and
  Forge expressions; it now keeps the expansions open at each character, innermost last: a
  parameter expansion, inside which separators and `#` are part of the word, or Bash's `${ cmd; }`
  command substitution, whose separators keep their meaning. `${{` stays a Forge expression and
  the second `$` of `$$` opens nothing. The independent review found that a first form, a depth
  count, lost three gaps that the old reader raised correctly: a `#` inside an expansion read as a
  comment, `$${`, and a command substitution nested in an expansion. The stack answers all three,
  and a comparison of the old and new reader over the reviewed inputs flips only the two shapes
  that the proposal names. A shell parser (bashlex, tree-sitter-bash) was considered and left for
  the design Change after the 0.2.0 tag, which also answers the five misreadings that would add a
  gap.
- **One lane status command.** The recovery reuses `lane_status_command` of
  `adapters/mutation/lane_retirement/continuation.py`, which admission already may import, rather
  than defining a second function of the same name.

## Risks / Trade-offs

- [A test that compares a rendered command with an f-string of a root holding special characters
  would now differ] → the suite's temporary roots hold only safe characters, for which
  `shlex.join` writes the same text; one regression uses a root with a space.
- [An unreadable ticket is still not listed] → listing it would need a projection of a record that
  cannot be read; the count, not the listing, was wrong.
- [An unbalanced `${` hides a later separator] → Bash rejects such a step with "unexpected EOF",
  so the gap it loses is on a step that cannot run.
