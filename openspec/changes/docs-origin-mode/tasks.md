# Tasks

## 1. The retained-origin mode check

- [ ] 1.1 Let `read_regular_bytes` in `src/ethos/adapters/repo/content/observation.py` take whether
      the file is executable instead of one exact mode, refusing a group or other write bit and
      execute bits that disagree, and pass it from `_verified_document_origins`. Done when
      `tests/unit/repository/test_paradigm_retained_origins.py` verifies modes 600 and 644 (not
      executable) and 700 and 755 (executable), refuses 664, 646, 666, 1644 and 755 on a
      non-executable original and 775, 4755, 2755 and 644 on an executable one, and refuses an
      origin commit that does not exist.

## 2. Requirement text and records

- [ ] 2.1 Add "A retained original's mode verifies by its write and execute bits" and restate "A
      verified retained original is not an authored document" in the delta of
      `repository-paradigm`. Done when strict validation accepts the Change.
- [ ] 2.2 Add the changelog entry (`CHANGELOG.md`). Done when the documentation gates pass on the
      head.

## 3. Lane only

- [ ] 3.1 Pass the readiness tier at the lane head. Done when it passes on the committed head.
