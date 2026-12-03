+++
title = "No cold full proof meets the 900-second requirement"
state = "open"
since = "v0.2.0-beta.11"
fixed_in = ""
workaround = "none"
+++

The accepted requirement "Complete verification throughput preserves assurance" sets 900 seconds as
the temporary acceptance threshold of a complete proof on the declared reference workstation,
preparation and cleanup included. In a full proof of a lane after 0.2.0-beta.10, measured on
2026-11-17, the gate `unit-architecture` alone took 1,264.6 seconds and `local-install-smoke`
645.3 seconds, so no cold proof meets it.

No release's own tree was measured; v0.2.0-beta.11 is the first tag after the measurement. The
design of the Change `gate-reuse` amends the requirement when its first gate arms.
