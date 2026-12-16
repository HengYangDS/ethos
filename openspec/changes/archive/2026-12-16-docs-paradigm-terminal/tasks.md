# Tasks

## 1. The declaration

- [x] 1.1 Declare `decision_fields = ["decision_id", "decision_status", "date"]` in `[documents]` of
      `src/ethos/contracts/paradigm/paradigm.toml`, held by `DocumentConventions`, which refuses to
      load when it drops `decision_id` or `decision_status` or repeats a metadata field. Done when
      a declaration test covers both refusals and the docs registry and decision identity tests
      pass unchanged.
- [x] 1.2 Add `document-metadata-keys` and `decision-record-form` to the `reporting` list. Done when
      the paradigm loads with both.

## 2. The gaps

- [x] 2.1 Report `document-metadata-keys` in `src/ethos/repository/paradigm/documents.py`: a key
      outside the declared fields for the page's role or a numbered record's name, or declared keys
      out of order, on a page with readable front matter. Done when convention cases cover an extra
      key, a capitalised key, `date` on a page that is neither a decision role nor a record name, a
      record in order, a record out of order and a page without front matter.
- [x] 2.2 Report `decision-record-form` there: a missing or malformed `date`, a body status or date
      line, a path in the decisions directory that is neither a record nor its README, and a number
      without an index row. Done when convention cases cover each and a conforming directory reports
      nothing.
- [x] 2.3 Bring the shared conforming tree in `tests/support/paradigm.py` to the form (no second
      index, a dated record with its index row). Done when the paradigm, repair, next-action and
      staged admission tests that read it pass, and ETHOS's own paradigm report names neither
      obligation.

## 3. Readers

- [x] 3.1 Name both reporting obligations and the decision fields in the Docs Registry's
      decision-record and metadata sections, and add the `[Unreleased]` changelog line. Done when
      the docs gates pass.
