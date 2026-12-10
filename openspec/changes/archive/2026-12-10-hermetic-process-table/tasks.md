## 1. Bind the empty process table

- [x] 1.1 `tests/conftest.py`'s `_hermetic_process_environment` binds `retirement.run_command` to a
      completed process with no output and leaves it unbound for an item that carries
      `host_process_table`; the fixture's docstring says why. That one name is what
      `process_commands` resolves in its own module on every call, so it binds every importer:
      `retention/apply.py` imports the function itself, the other callers go through the module. The
      model review's first comment named this binding; a first attempt at it moved `apply.py` to a
      module import instead, which the static precheck refused on 2026-12-10
      (`module_layout_package_root_submodule_import`), and the direct import stayed.
- [x] 1.2 `.config/checks/pytest/pytest.toml` declares `host_process_table: the test proves the
      host's real process table; the hermetic binding leaves it unbound.` in `markers`, so the
      configuration's `strict = true` admits it.

## 2. Mark the tests that prove the real observation

- [x] 2.1 One run of the affected area with the empty table as the default names every test that
      needs the host table. Seven decorators in three files: `test_exit.py`'s
      `test_a_running_process_that_uses_the_runtime_blocks_the_exit`; `test_retirement.py`'s
      `test_unknown_operational_observation_defers_cleanup`,
      `test_process_observer_resolves_native_authority` and
      `test_live_native_process_keeps_generation_until_exit`; `test_retirement_listing.py`'s
      `test_a_listing_can_leave_out_one_process`,
      `test_a_failing_process_lister_leaves_consumers_unknown` and
      `test_a_host_without_a_process_lister_removes_no_generation`. No other test takes it.
- [x] 2.2 Removing the marker from each marked test makes it fail on the empty table (observed for
      all seven in the run that named them, 2026-12-10 06:44, `--maxfail=200`), and with the markers
      in place the three files pass: 15, 35 and 31 passed.

## 3. Prove the Change

- [x] 3.1 The affected area passes with the empty table and the markers in place: the full precheck
      on tree `8a960fb5` ran 365 of 532 test files and reported 7,156 passed, 1 skipped, 0 findings
      (2026-12-10 07:58). After the binding was narrowed to one name, the four architecture shards
      passed on the lane's content at 22:51 (87, 154 and 60 passed; the first shard had passed at
      22:36), and the two files of the second repair passed on their own (17 and 26 passed). After
      review r5's three code answers, the five files they touch passed together under the
      repository's own pytest configuration (114 passed, 2026-12-11 00:52), and the four
      architecture shards passed again on the new content `510c7e6a` (25, 87, 154 and 62 passed,
      00:52).
- [x] 3.2 `openspec validate --all --strict` reports 66 passed, 0 failed for this Change, and the
      lane's formatter reports no diff on the committed paths.

## 4. Answer the model review of the lane head

- [x] 4.1 `tests/architecture/test_pytest_configuration.py` pins the seven marked cases as
      `(file, test)` pairs and reads every test file's decorators, so a case that gains or loses
      `host_process_table` fails the suite until the set is edited with it. Removing one marker in a
      scratch copy made the check name the one missing case (2026-12-10).
- [x] 4.2 `tests/architecture/test_gap_registry.py` keeps each accepted title with the specs that
      carry it: a guarded title that two specs carry is refused as `ambiguous`, and a requirement
      with no name is refused by its spec instead of folding into `""`. The copy test rebinds a
      handed row's `guards` and reads the registry unchanged instead of asserting its container.
- [x] 4.3 `tests/unit/cli/land/publication/test_effect.py` asserts the release-tag refusal's whole
      `required_gaps` list, five gaps, instead of its first. The three files pass: 35 passed.
- [x] 4.4 The second review's four findings in this lane's own code are answered: `parse_table`
      types every field a consumer reads (`owner`, `detail`, `meaning`, `repair` as a non-empty
      string; `reserved` as a boolean) and checks `family` as a table of string pairs, so
      `owner = ""`, `owner = 3`, `reserved = "false"` and an array `family` each fail where the
      table is read instead of in a distant caller. The conftest comment names `own_markers`, the
      function the code calls. Four shape cases and one family case pin them; removing the checks
      turned two cases red, and the restored file passed 18 of 18.

## Workflow follow-up

- Take the independent review of the whole lane head after this Change's code is in it, then run the
  full proof at the archived head in one host ticket and land through the kit's chain.

## Out of this Change's scope, recorded so the next Change starts from them

- The suite's hermeticity covers the `ps` process table only. `open_files.observe_open_files`
  reaches the host through `shutil.which("lsof", …)` in its own module, and
  `tests/unit/lanes/retirement/test_content.py` asserts a complete scan without patching it. A
  change that binds both observers belongs to a Change of its own.
- [x] 4.5 The whole-window review's seven comments are answered in the lane's own code: the
      requirement-title reader refuses a non-string `name` instead of stringifying it; `family`
      refuses an empty prefix and an empty meaning (`""` matches every code, so `registered()`
      would always pass); a blank `guards` title is refused with the other bad shapes; the proof
      operation case observes through the three functions `_proof_context` calls rather than
      faking the private helper and its tuple order; the release-tag case uses the null OID, so
      the drift gap it used to pin was the fixture's, and the list now names the real
      `release_tag_not_declared`; and the `-O` probe derives pytest's exception from
      `pytest.fail.Exception` rather than a literal. The four files pass: 47 passed.
- [x] 4.6 The tail read's five comments are answered: the `-O` expectation mirrors the probe's
      `__name__` rendering; `_read_family` uses `strip` so `" "` is blank like `""`; `guards` with a
      blank title is pinned by two shape cases; the absent ref's null OID is derived with
      `zero_oid(repo)` at the repository's native width; and a separate case keeps a nonzero
      `expected` so `release_tag_immutable` stays covered. That case was shown red with the refusal
      removed; the three files pass: 44 passed.
- [x] 4.7 The last segment's one comment is answered: the blank-family test now feeds `" "` and a
      whitespace meaning, so `_read_family`'s `strip` is the behaviour it pins. Removing `strip`
      turned it red; the restored file passed it.
