+++
title = "Without the release build of its head, the release install smoke refuses a leftover wheel and does not name the missing build"
state = "open"
since = "v0.2.0-beta.1"
fixed_in = ""
workaround = "Run the release build for the same head before the install smoke."
+++

`nox -s install_smoke -- --release --expect-head <head>` takes the one wheel under
`build/artifacts/release/python`, which only the release build writes, and compares its build
identity with the head's. Run without the release build of that head, it reads a wheel that an
earlier release build left and refuses: a wheel of an earlier layout with
`hook_runtime_wheel_build_identity_invalid`, a wheel of another head with
`release_wheel_build_identity_stale`. Neither refusal says that the release build of the head has
not run.

Measured on the accepted root on 2026-11-16, with a wheel of an earlier layout; the comparison was
read in the code on 2026-12-03. The selection and the comparison are both in v0.2.0-beta.1; earlier
releases were not read.
