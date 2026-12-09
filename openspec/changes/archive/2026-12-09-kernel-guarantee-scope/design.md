# Design

## Context

The product design contract says what ETHOS is and promises; the accepted specifications state its
obligations. Both hold promises of two kinds that are not told apart today: what the product admits,
effects and attests itself, and rules that agents and people follow when they choose work or judge
feedback. A reader of `repository-governance` finds "ETHOS SHALL support feedback closure" beside
requirements that a refusal code enforces, and cannot tell which the product keeps.

The kernel's invariants are enforced by refusal codes registered in
`src/ethos/contracts/codes/gaps.toml` and by tests, and they leave evidence as Attestations in
`refs/ethos/attestations-set` and records under the Git common directory. The 36 declared gates are
quality and structure checks that `prove` runs; one of them, `ci-projection`, also keeps forge
projections faithful to the loop. Twenty-one refusal codes that guard the loop are named by no test
file (by exact token; the Change's evidence is kept with its preparation).

Two open Changes touch the same ground: `gap-code-literals` gives literal codes their own registry
rows, and `specification-governance` defines how a requirement title is cited. Neither has a lane.

## Goals / Non-Goals

**Goals:**

- One test sorts every promise made to a governed repository: a kernel guarantee, an extension's
  rule, or a product requirement.
- Accepted text promises as kernel only what the product enforces.
- The map from each kernel invariant to the refusals that enforce it has one source, kept in the
  gap registry, and a test that fails when it names a requirement that does not exist.
- Every kernel refusal that no test exercises gets a test that does.

**Non-Goals:**

- The efficacy of the quality and structure gates; that is the quality owner's ledger.
- The archive Attestation's predicate; it is read separately.
- A term-to-symbol lexicon of the contract.
- Any new refusal, gap code or gate.

## Decisions

**The three classes.** A kernel guarantee is what ETHOS derives from accepted intent and fresh
facts, admits, effects, checks against the effect's own result, and attests; this includes the next
action that `status` derives and the post-observation of an effect. An extension is a judgement that
accepted intent does not decide, or an observation of use beyond the effect's own result; rules and
OpenSpec records carry it, and the kernel neither enforces nor attests it. A product requirement
describes what ships (supply, platforms, ETHOS's own release policy). Rules for building ETHOS
itself are a fourth group and are not promises to governed repositories, so the sorting applies only
to the latter. Alternative considered: two classes. It left the release policy and supply rules
without a place, and a first reader found that it misclassified the kernel's own post-observation.

**Where a subject splits.** Lifecycle exit and handoff each have an admitted, attested effect, which
is kernel, and a choice (when to leave, what to hand off), which is an extension. Formation,
adoption, upgrade and runtime activation are kernel. An adapter that does not exist yet is outside
the map until it exists.

**The contract states the scope where it is already read.** The trust-kernel paragraph of the
"Product" section gains the scope and the classes. That section is among those the product passes to
an adopter's agents, so the scope reaches them without a new section; no section is renamed, so no
reader that selects sections by title changes. The passages that promise an extension as kernel are
reworded sentence by sentence, each keeping its kernel sentence. Invariant 13 keeps its number.

**Requirements keep their identity.** A requirement's title is its identity. The five feedback
requirements keep their titles and bodies and gain one sentence that names them as the agent
method's rules. One requirement whose title promised a fallback that the body does not give is
renamed to what it guarantees. Every scenario is restated unchanged except one `THEN` line, which
names the proof that a closing Change needs instead of a closure refusal that no code raises. A
scenario that asserts kernel admission under a feedback requirement stays where it is in this
Change: official OpenSpec refuses a `MODIFIED` block that drops a scenario. Its move to the
admission requirement it belongs to is a conserving move of its own, after the archive.

**The map lives in the gap registry.** A registry row that guards a kernel invariant names the
requirement titles it guards in a `guards` array; a code can guard several. A guarded code has its
own row, so a code that is registered only through a family prefix gets one when it is guarded. No
guarded code was: each already had a row, so this Change adds none and `gap-code-literals`
keeps its whole scope; the kernel requirement this Change adds tells it to name `guards` on a row it
adds for a guarded code. The registry's test reads requirement titles through OpenSpec's own
`show --json`, as the archive readiness reader already does, and checks that every guarded title
exists and that at least one test file names every guarded code. That check is a floor; the evidence
that a refusal is exercised is a run that removes the refusal and sees a test fail, made once for
each code this Change adds a test for. Alternative considered: a separate map file. It would list
code names a second time beside the registry that owns them.

**Kernel requirements without a refusal.** Requirements such as the minimal semantic kernel and the
continuation derivation are kernel by the classes but are enforced by construction and tests, not by
a refusal code, so they carry no `guards` row. The map covers what refusals enforce, and says so.

## Risks / Trade-offs

- [A text floor passes a test that names a code without asserting its refusal] → The runs that
  remove each refusal are the evidence for the codes this Change covers; the floor only keeps a
  guarded code from losing every test.
- [The title reader shells out to OpenSpec in an architecture test] → One call per specification,
  cached for the run; the cost is measured at the lane, and a parse of the specification files is
  the fallback if it exceeds the architecture tests' bound.
- [Rewording contract passages that adopters' agents read changes their guidance] → The change
  narrows a promise and adds no duty; a governed repository's files do not change. The one governed
  repository that cites these sections (as narration sources) is told after the landing.
- [A misplaced scenario stays under an extension's requirement until its move] → The added sentence
  names the closure rule of that requirement's body, not the admission that the scenario asserts.
