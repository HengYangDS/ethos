# Proposal

## Why

mise 2026.11.15 narrowed what a lockfile may decide for a project that is not trusted: "until the
project is trusted, mise takes a lock entry's backend only when it is the one the registry selects
for that version" (mise pull request 16092). Safe mode, in which ETHOS resolves native supply,
loads every project so: under it the entry is ignored whether or not the project is trusted.

One test of that resolution writes its own lock entry for `npm` and binds it to `npm:npm`. mise's
registry lists `aqua:npm/cli` first for `npm` and `npm:npm` after it. Under 2026.11.15 mise ignores
the entry, warns, and reports that `npm` is not in the lockfile, so
`test_native_idiomatic_declaration_survives_locked_input_isolation` fails wherever the selected
mise is 2026.11.15, and with it the behavior gate of every full proof there.

The product resolves as before. With the registry's selection in the entry, safe-mode resolution
returns `node` and `npm` at the versions that `package.json` owns, and mise prints no warning.

## What Changes

- The test asks native mise which backend its registry selects for `npm` and writes that backend
  into the lock entry. It no longer declares the alias `npm = "npm:npm"`, which no assertion of
  the case reads.

Not breaking: one test only.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes, so `skip_specs: true` applies.

## Impact

`tests/unit/adapters/toolchain/test_mise.py`.
