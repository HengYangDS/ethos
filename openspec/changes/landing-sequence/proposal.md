# Proposal

## Why

A landed Work Lane reaches both peers through an order that one adopter's session keeps with
private scripts. openai-responses-proxy's `docs/operations/forge-operations.md` states the
order, and its `build/runtime/work/issuer-boundary-design/scripts/` carries it in 12 untracked
bash files of 675 lines: `ethos land --apply`, the proposal ref and pull request, a wait for the
hosted `Admission` job with a bounded rerun of jobs no runner acquired, the closeout, `dev` to
GitHub then GitLab under one host ticket, `main` only after the same head's `dev` passed, and
the copy of a lane's evidence before retirement. On 2026-12-10 three landings took 60, 52 and
(stopped) minutes, and the session relayed the gaps to ETHOS the same day.

ETHOS owns each step alone and none of the order. Read on dev `41006de94` (2026-12-17): no
command opens or reuses a pull request; no admission job is a verdict; publication takes no
host ticket and has no peer order; a release ref's hosted runs refuse nothing; and
`work_lane_dirty` still refuses retirement of a lane that holds its own proof logs. This is the
class `release-copies-run` and `supply-currency-verb` name: a law one session's scripts execute.

## What Changes

Candidates for a design; none is decided. The relay's five steps hold six missing pieces.

- **The order is the product's.** One `ethos land` continuation carries a landed head through
  the declared peers in the declared order and stops at the first unpassed admission, each step
  on its own preview's receipt.
- **Opening the pull request.** ETHOS opens or reuses the pull request of the lane's proposal
  ref instead of only reading reviews.
- **A named admission job.** A repository declares the job per peer that is the verdict
  (GitHub `Admission`, GitLab's pipeline), the command waits for the head's hosted run, and a
  run whose only failures are jobs no runner acquired is rerun up to a bound; any other failure
  is a verdict. `forge-command`'s `ethos forge job retry` already names the single-job rerun.
- **Publication under one ticket, in order.** Closeout, `dev` to GitHub, then GitLab, the
  pipeline's guest jobs held under one host ticket; `main` only after the same head's `dev`
  passed its own admission, which GitHub's protected `main` already enforces and GitLab does
  not. `guest-pipeline-admission` owns the ticket's hold; this row owns the order around it.
- **Where a lane's evidence goes.** A declared place for the untracked evidence a lane holds so
  retirement needs no copy by hand. `proof-output-scratch` says such evidence stays what it is
  today; that decision is revisited here.

Not in this Change: any behaviour inside the frozen beta (DR-0040); the scripts stop executing
the order only when this lands. Nothing here is a new refusal: a named job and the
unacquired-only rerun are reporting and classification over runs ETHOS already reads (DR-0035);
if a later design needs a new refusal, it goes to the owner as one question with R14 read first.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None while this Change is a draft, so `skip_specs: true` applies. Its delta arrives with its
tasks.

## Impact

The landing and publication commands, the hosted-run reader, the retirement of a landed lane,
and the repository declaration that names its admission job. Until it lands, the proxy session's
scripts stay the executor and nothing asks it to stop.

Owner: this session (fd46489c), carrying the relay of the openai-responses-proxy session.
Next action: size the six pieces as rows at the cut after 0.2.0; the release lead and the
proxy session read the draft at their next land. Read again: at the 0.2.0 release.
