+++
title = "No command repairs an unsigned commit inside a Work Lane's unpublished range"
state = "open"
since = "v0.2.0-alpha.5"
fixed_in = ""
workaround = "none"
+++

`ethos lane repair-signature --expect-head <commit>` repairs only the accepted branch's head. For
an unsigned commit inside a Work Lane's unpublished range it refuses with
`signature_repair_accepted_head_stale`, and its next action repeats the same `--apply --authorize`
request, which refuses the same way. Its `--census` and `--rebuild` modes only read.

Measured by a governed repository's session on 2026-11-18 under 0.2.0-beta.10, on three commits of
one lane, and read in the code on 2026-12-03. The check came on 2026-09-12, first in
v0.2.0-alpha.5.
