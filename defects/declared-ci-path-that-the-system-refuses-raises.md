+++
title = "A declared CI file path that the system refuses raises instead of reading as a gap"
state = "open"
since = "v0.2.0-alpha.5"
fixed_in = ""
workaround = "Keep every component of a peer's `ci_surface` under 256 bytes and free of NUL bytes."
+++

The publication declaration names a CI file for each peer (`ci_surface`), and the compilation of
the declaration judges that path in the worktree. A path that the operating system refuses is not
caught there. A component over 255 bytes raises `OSError` (file name too long) on Python 3.12 and
3.13 and reads as missing on 3.14; a NUL byte raises `ValueError` on 3.12, 3.13 and 3.14. Either
should read as the declaration's gap `publication_topology_peer_ci_surface:<peer>_missing:<path>`.

Of the callers of the compilation read on 2026-11-30, three catch a `ValueError` and name its
text as a gap (the peer feed, the public path of a rebuild, the hosted observation), and none
catches the `OSError`. The proof's commit-range gate, the publication admission and the
publication's preflight catch neither where they call it.

Found on 2026-11-30 by calling the path reader with both values on Python 3.12.16, 3.13.18 and
3.14.10, and the reader of v0.2.0-alpha.5 on 3.12.16 and 3.14.10. What each command then reports
was not run.
