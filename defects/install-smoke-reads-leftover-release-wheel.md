+++
title = "The release install smoke installs a wheel that an earlier release build left"
state = "open"
since = "v0.2.0-alpha.5"
fixed_in = ""
workaround = "Run the release build for the same head before the install smoke."
+++

`nox -s install_smoke -- --release --expect-head <head>` takes the one wheel under
`build/artifacts/release/python`, which only the release build writes, and does not check that the
build of this head wrote it. Run without that build, it installs a wheel that an earlier release
build left. A wheel of an earlier layout is refused with `hook_runtime_wheel_build_identity_invalid`,
and a wheel of another head with `release_wheel_build_identity_stale`.

Measured on the accepted root on 2026-11-16, with a wheel of an earlier layout. The selection of
the wheel came on 2026-09-21, first in v0.2.0-alpha.5.
