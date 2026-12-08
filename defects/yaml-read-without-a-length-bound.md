+++
title = "ETHOS reads YAML of any length, and some YAML scalars take quadratic time"
state = "open"
since = "v0.2.0-beta.1"
workaround = "Keep tracked YAML carriers short; none in the governed repositories is near the size that matters."
+++

Every YAML read in ETHOS (`yaml.safe_load`, `yaml.safe_load_all`, and `yaml.load` with a
`SafeLoader` subclass) reads a text of any length. PyYAML builds some YAML 1.1 scalars in time that
grows faster than their length: on 2026-11-27, with PyYAML 6.0.3 on this host, a value of 100,000
sexagesimal parts (`59:59:…`, 300 KB) took 2.3 seconds to read. A tracked YAML carrier of a few
megabytes could hold a report or a proof for minutes. No reader bounds the length; a template patch
with a 128 KiB bound is in no release (read on `dev` 8a60f0c90 and at `v0.2.0-beta.14`, 2026-12-09).
Read in the source and measured on 2026-11-27; the length at which a report stalls is not measured.
