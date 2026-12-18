# Design

## Context

See proposal.md for the seven findings. Each fix stays inside the module that owns the behavior;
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
- **A depth count for parameter expansions, not a parser.** The reader already walks quotes,
  escapes and Forge expressions; an open `${` raises a depth and its `}` lowers it, and a separator
  counts only at depth zero. `${{` stays a Forge expression and `${` before a blank or `|` stays
  Bash's command substitution, so no shape the reader treats as a program today changes except the
  two named in the proposal. A shell parser (bashlex, tree-sitter-bash) was considered and left for
  the design Change after the 0.2.0 tag, which also answers the five misreadings that would add a
  gap.

## Risks / Trade-offs

- [A test that compares a rendered command with an f-string of a root holding special characters
  would now differ] → the suite's temporary roots hold only safe characters, for which
  `shlex.join` writes the same text; one regression uses a root with a space.
- [An unreadable ticket is still not listed] → listing it would need a projection of a record that
  cannot be read; the count, not the listing, was wrong.
- [An unbalanced `${` hides a later separator] → the shell rejects such a step as a syntax error,
  so the gap it loses is on a step that cannot run.
