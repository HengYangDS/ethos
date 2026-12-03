+++
title = "The configuration reference contradicts the ruling on `pythonpath` for a pytest carrier outside the root"
state = "open"
since = "v0.2.0-beta.11"
fixed_in = ""
workaround = "Declare no `pythonpath` in a pytest carrier outside the repository root, let the environment own the import path, and run commands from the root."
+++

With an explicit configuration file, pytest 9.2.0 resolves `pythonpath` against that file's
directory and does not normalise it, so modules import under paths that hold `..` segments and
test node identities repeat; one governed repository counted 3,904 equal node identities. The
ruling of 2026-11-14 is that such a carrier declares no `pythonpath`. The configuration reference
says the opposite: its native `pythonpath` entries are relative to the configuration directory and
resolve to the repository and its `src/`. ETHOS's own carrier, `.config/checks/pytest/pytest.toml`,
declares them.

The ruling was made on the day of the tag of 0.2.0-beta.10, and whether it came before that tag was
not read, so the entry names the first release after it. The other half of the same documentation
gap is the entry `ethos-role-attribute-undocumented`.
