+++
title = "The 0.2.0-beta.13 release note states an intermediate OpenSpec version and package count"
state = "closed"
since = "v0.2.0-beta.13"
fixed_in = "v0.2.0-beta.14"
workaround = "Read `package.json` and `package-lock.json` at the `v0.2.0-beta.13` tag for the embedded OpenSpec version and the package set; the GitHub release page carries an appended correction."
+++

The 0.2.0-beta.13 changelog section says the embedded OpenSpec CLI moves from 2.0.0 to 2.2.0, that
the npm lock adds eight packages, and that the tar override removes four of them again. The tag
`v0.2.0-beta.13` (commit `67e87340b`) records `@fission-ai/openspec` 2.3.0 in `package.json` and
the lock, with `skills` 1.9.0 and the `tar` 8.0.4 override, and the changelog entries for three
steps the tag contains — the supply move and the two changes that came with it — stood under
`[Unreleased]` at that commit: the release contains steps its section did not describe as
released.

Cause: the section was written as prose before the supply move's last step, and nothing re-derived
its version and count from the tag's lock; the after-release journey and read-back did not run on
that release. The published GitHub release page keeps its original text and carries a dated
correction appended on 2026-12-05; `CHANGELOG.md` gains a `Fixed` entry under `[Unreleased]` and the
final-step entry moves into the 0.2.0-beta.13 section, both through
`beta13-release-notes-correction`. A check that compares a release page with its tag is not part of
that repair and needs its own Change.
