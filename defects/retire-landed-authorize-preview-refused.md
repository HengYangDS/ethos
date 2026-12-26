---
title: "The help of lane retire landed lists --authorize for the preview that refuses it"
state: "open"
since: "v0.3.0-beta.1"
workaround: >-
  Pass `--authorize` only with `--apply`; the preview refuses the flag with
  `command_field_refused:authorize`.
---

`ethos lane retire landed --help` lists `--authorize` among the verb's options, but the preview
operation does not take it: running `ethos lane retire landed --authorize` without `--apply`
selects the preview and refuses with `command_field_refused:authorize`, a usage refusal rather
than a gap report. Reproduced on 2026-12-26 at `f9627cf00`. The operation selection
(`src/ethos/contracts/operations/declaration.py`) refuses any field the selected operation does
not accept, and the help lists every flag of the verb without saying which operation takes it.

Reported by session `DR-0060 prefix isolation gate DR-0070` on `di-effect`, which hit the refusal
while previewing the retirement of a landed lane.
