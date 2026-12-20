# Tasks

## 1. Key the stated gates by the listing

- [x] 1.1 State in the header of `src/ethos/contracts/gate-inputs.toml` that the open-file
      observation does not see a stat, so every stated key covers the listing; done when the table
      parses and its packaged-table test passes.
- [x] 1.2 Add the mode and name of every committed path, with a symbolic link's blob, to the key of
      every stated gate; done when the key test shows an added, removed or re-moded unselected path
      moves the key, a link's new target moves it, and a content change of an unselected file does
      not.
- [x] 1.3 Name the listing in the input-key section of `docs/architecture/gate-runner.md`; done when
      the docs gates pass.

## 2. Verify

- [x] 2.1 The new key cases fail on `a47119c69` and pass on the fix; the gate input tests, the
      architecture tests and the static checks pass.
