# Tasks

## 1. Record the decision

- [x] 1.1 Add `docs/decisions/dr-0042-seven-role-homes.md` in the record form (front matter keys in
      order, the five sections, `updates: DR-0027`, `current_owner` the repository-paradigm
      specification) and its row in `docs/decisions/README.md`. Verified when the `docs-registry`
      gate reports no gap for the record and the index.
- [x] 1.2 Mark DR-0027: `updated_by: DR-0042` in its relations and "(Added to by DR-0042.)" on the
      five items DR-0042 adds to (the two limits, the texts it succeeds, the texts it narrows, the
      contract sentence, the closed vocabulary of planes); change its index status to "Accepted,
      updated by DR-0042". Verified when the gate reports no gap and the rest of DR-0027 is
      byte-identical.

## 2. Correct the documentation law

- [x] 2.1 Add the Docs Registry section on page state, role homes and language variants, and correct
      the state list, the reader floor's states, the vocabulary ownership, the history carrier and
      the portability boundary's two sentences. Verified when no current page names the departed
      states as current and the gate passes.
- [x] 2.2 Name the vocabularies in the Product Design Contract's documentation paragraph. Verified
      when design integrity and the docs gates pass.
- [x] 2.3 Replace the documentation root's tables of ETHOS's own shape and its sentence that the shape
      binds no adopter with the role homes, ETHOS's pages in them and the three directories outside
      them. Verified when the docs gates pass and no current page says ETHOS's shape binds no
      adopter.

## 3. Check the Change

- [x] 3.1 The repository's format check, `openspec validate --all --strict`, the `docs-registry`,
      `markdown-links`, `markdown-lint` and `prose` gates, and the installed-navigation test in
      `tests/unit/repository/test_context.py` pass on the lane's head.

## Workflow follow-up

- Take the independent review of the lane head, then run the full proof at the archived head in one
  host ticket; landing waits for the owner's word.
- When it lands, tell the owner of the direction-carriers draft that its step 5's two text rows are
  done.
