# Design: reading the candidate fresh while a proof waits

## Context

See proposal.md — Why. `candidate_current` returns a closure that `admitted_full_proof` calls
before each poll. The closure resolves the candidate with
`git_stdout(root, "rev-parse", "--verify", "--quiet", ref)`. `git_stdout` calls `run_git`, which
asks `invocation_facts.sharing_key`: with no environment override and no spooled output, a
declared `"ref"` read is keyed by `(generation, root, args, …)` and retained for the life of the
scope. Nothing in the wait loop calls `bump_generation()`, so the first poll's answer is returned
for every later poll. `is_ancestor` also runs through `run_git`; its key holds the candidate
object, which itself stays the stale one while the ref read is shared.

Two existing properties of the same path make a fresh read a one-argument change. `run_git`
builds its environment with `git_environment(env=env)`, where a `Mapping` overrides nothing and
keeps every base setting; and `sharing_key` skips lookup and retain whenever `env is not None`.
`read_kind(("rev-parse", "--verify", …))` is `"ref"`, not `None`, so the call neither shares nor
ends the generation of other reads.

## Goals / Non-Goals

**Goals:**

- Each call of the closure reads the candidate ref as the repository holds it now, inside an
  invocation scope, so a moved candidate makes the next call answer False.

**Non-Goals:**

- Changing the sharing rules of `invocation_facts` for other readers.
- Changing when `admitted_full_proof` calls the closure or the `candidate_base_stale` refusal.

## Decisions

1. **Read the candidate through `run_git(..., env={}, check=False)`.** A non-`None` environment is
   the existing, general way a read opts out of sharing; no new parameter on `git_stdout`,
   `run_git` or `invocation_facts`. The alternative — calling `bump_generation()` on each poll —
   would drop the cache for every other shared read in the process and make a gate module reach
   into `invocation_facts` plumbing. The alternative — a `fresh=True` flag on `git_stdout` that
   passes an environment — adds an option with one caller for the same effect.
2. **A failed `rev-parse` still means "no candidate".** The call keeps `check=False` and takes
   `stdout.strip()` only when `returncode == 0`; an absent ref yields `""` and the closure answers
   True, as before. `check=True` would turn a clone without the candidate branch into a failure.
3. **The regression reproduces the defect inside `invocation_scope()`.** The existing
   `test_only_a_work_lane_behind_its_candidate_is_stale` judges the closure outside a scope, where
   nothing is shared. The new test enters a scope, calls the closure (True, and the read is now
   retained), moves `candidate/dev` with `commit_fixture_file` (which runs Git outside `run_git`
   and so leaves the in-process generation alone), and asserts the next call answers False. On the
   old code the second call reuses the first read and answers True; on the fix it reads the moved
   ref.

## Risks / Trade-offs

- Each poll now starts one extra `git rev-parse` process; the poll interval is seconds and the
  proof holds a slot for minutes, so the cost is negligible.
- `is_ancestor` stays a shared read. Its key contains the candidate object, so after the fresh
  read returns a new object the ancestor question is asked anew; the only shared case is the old
  object asked again, whose answer cannot change.
