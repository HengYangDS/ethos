# Proposal

## Why

mise 2026.11.15 narrowed what a lockfile may decide for a project that is not trusted: "until the
project is trusted, mise takes a lock entry's backend only when it is the one the registry selects
for that version" (mise pull request 16092). Safe mode, in which ETHOS resolves native supply,
loads every project so: under it such an entry is ignored whether or not the project is trusted.

One test of that resolution takes two versions from `package.json`, the runtime `node` and the
package manager `npm`, and writes its own lock entry for `npm`, bound to `npm:npm`. mise's registry
lists `aqua:npm/cli` first for `npm` and `npm:npm` after it. Under 2026.11.15 mise ignores the
entry, warns, and reports that `npm` is not in the lockfile, so
`test_native_idiomatic_declaration_survives_locked_input_isolation` fails wherever the selected
mise is 2026.11.15, and with it the behavior gate of every full proof there.

The product resolves as before. The `npm` half of the fixture cannot be rebuilt by hand: with the
registry's backend in the entry mise resolves the version, and then looks for the executable
through that backend's package metadata, which a stand-in install does not carry.

## What Changes

- The test no longer declares a package manager in `package.json`. It keeps two enabled tools,
  each with a backend of mise's own: `node`, whose version `package.json` owns, and `python`, whose
  version `.python-version` owns. Every sentence that it held for two tools stays: each file is
  carried into the disposable copy, native mise reports each version active and installed from its
  idiomatic file in that copy, the locked environment runs both, and the declaration without the
  files is refused.

Not breaking: one test only.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes, so `skip_specs: true` applies.

## Impact

`tests/unit/adapters/toolchain/test_mise.py`. After this Change no test of ETHOS resolves a package
manager from `package.json`.
