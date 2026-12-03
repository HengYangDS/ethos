+++
title = "A caught refusal that carries no gap code passes the mutation proof's check"
state = "open"
since = "v0.2.0-beta.3"
fixed_in = ""
workaround = "none"
+++

Three readers take a caught refusal's gaps from the error's text or from its outcome, which is
empty for a refusal that carries none. The mutation proof's check for source changes then finds no
gap and lets the proof continue. Dependency acceptance fails with an `IndexError` instead of giving
a result, and the readiness of a commit rebuild answers `block` with empty `required_gaps` and no
next action. The shared reader `refused_gaps`, which never answers none, exists, and none of the
three uses it.

Found by a code review on 2026-11-16 and read again in the code on 2026-12-03. No run has been seen
to raise a refusal without a gap code. The three readers came in v0.2.0-beta.3, v0.2.0-beta.7 and
v0.2.0-beta.9.
