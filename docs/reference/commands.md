---
subject: ethos:commands
role: reference
state: canonical
relations: {}
---

# Command Reference

Purpose: list every ETHOS command with its arguments and options, the groups a help listing
hides included.
`python -m ethos.surface.cli.reference` writes this page from the command catalog.
Change the catalog, not the page.
The [Command Plane](command-plane.md) explains what the commands mean.

## ethos

```console
ethos COMMAND
```

ETHOS command plane.

## Table of Contents

- [`mcp`](#ethos-mcp)
- [`status`](#ethos-status)
- [`plan`](#ethos-plan)
- [`prove`](#ethos-prove)
- [`land`](#ethos-land)
- [`publish`](#ethos-publish)
- [`adopt`](#ethos-adopt)
- [`attestation`](#ethos-attestation)
    - [`record`](#ethos-attestation-record)
    - [`query`](#ethos-attestation-query)
    - [`release`](#ethos-attestation-release)
- [`forge`](#ethos-forge)
    - [`target`](#ethos-forge-target)
    - [`job`](#ethos-forge-job)
        - [`show`](#ethos-forge-job-show)
        - [`retry`](#ethos-forge-job-retry)
- [`host`](#ethos-host)
    - [`run`](#ethos-host-run)
    - [`status`](#ethos-host-status)
- [`hook`](#ethos-hook)
    - [`admit`](#ethos-hook-admit)
    - [`commit-range`](#ethos-hook-commit-range)
    - [`ref-update`](#ethos-hook-ref-update)
    - [`ref-transaction`](#ethos-hook-ref-transaction)
    - [`bind-trust`](#ethos-hook-bind-trust)
    - [`install`](#ethos-hook-install)
    - [`retire-supply`](#ethos-hook-retire-supply)
    - [`retire-records`](#ethos-hook-retire-records)
- [`lane`](#ethos-lane)
    - [`status`](#ethos-lane-status)
    - [`housekeeping`](#ethos-lane-housekeeping)
    - [`candidate`](#ethos-lane-candidate)
    - [`prewrite`](#ethos-lane-prewrite)
    - [`start`](#ethos-lane-start)
    - [`refresh-base`](#ethos-lane-refresh-base)
    - [`archive-change`](#ethos-lane-archive-change)
    - [`project`](#ethos-lane-project)
    - [`format`](#ethos-lane-format)
    - [`repair-paradigm`](#ethos-lane-repair-paradigm)
    - [`upgrade-from`](#ethos-lane-upgrade-from)
    - [`trust-commit-signer`](#ethos-lane-trust-commit-signer)
    - [`repair-signature`](#ethos-lane-repair-signature)
    - [`restore-accepted`](#ethos-lane-restore-accepted)
    - [`redact`](#ethos-lane-redact)
        - [`private-addresses`](#ethos-lane-redact-private-addresses)
    - [`retire`](#ethos-lane-retire)
        - [`abandon`](#ethos-lane-retire-abandon)
        - [`recover`](#ethos-lane-retire-recover)
        - [`absorbed-ref`](#ethos-lane-retire-absorbed-ref)
        - [`superseded`](#ethos-lane-retire-superseded)
        - [`landed`](#ethos-lane-retire-landed)
    - [`lease`](#ethos-lane-lease)
        - [`renew`](#ethos-lane-lease-renew)
        - [`resume`](#ethos-lane-lease-resume)
        - [`reacquire`](#ethos-lane-lease-reacquire)
        - [`takeover`](#ethos-lane-lease-takeover)
        - [`rebind`](#ethos-lane-lease-rebind)
        - [`revoke`](#ethos-lane-lease-revoke)
    - [`handoff`](#ethos-lane-handoff)
        - [`transfer`](#ethos-lane-handoff-transfer)
        - [`export`](#ethos-lane-handoff-export)
        - [`import`](#ethos-lane-handoff-import)
        - [`revoke-source`](#ethos-lane-handoff-revoke-source)
- [`release`](#ethos-release)
    - [`accept`](#ethos-release-accept)

**Commands**:

* [`adopt`](#ethos-adopt): Plan or apply ETHOS adoption for a repository, or preview and apply its exit.
* [`attestation`](#ethos-attestation): Record or query the sole Git-native Attestation set.
* [`host`](#ethos-host): Admit heavy local work through the host's one queue.
* [`land`](#ethos-land): Preview or apply candidate, accepted or release integration under current policy.
* [`mcp`](#ethos-mcp): Serve one existing repository or explicit absent formation target.
* [`plan`](#ethos-plan): Compile deterministic TransitionPlan.
* [`prove`](#ethos-prove): Produce proof readiness or one executed generic proof Attestation.
* [`publish`](#ethos-publish): Report readiness or project one exact publication operation.
* [`status`](#ethos-status): Inspect bounded truth, authority, gaps, coordination, and next action.

### ethos mcp

```console
ethos mcp --root PATH [OPTIONS]
```

Serve one existing repository or explicit absent formation target.

**Parameters**:

* `--root PATH`: **[required]**
* `--create-target, --no-create-target`: *[default: False]*

### ethos status

```console
ethos status [OPTIONS]
```

Inspect bounded truth, authority, gaps, coordination, and next action.

Each operation runs when exactly its flags are given:

- `status.inspect`: Inspect repository facts, authority, gaps, coordination and the next action.

**Parameters**:

* `--change STR`: Observe this active OpenSpec Change.
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos plan

```console
ethos plan [OPTIONS]
```

Compile deterministic TransitionPlan.

Each operation runs when exactly its flags are given:

- `plan.compile`: Compile the TransitionPlan and the gates it requires.

**Parameters**:

* `--changed`: Plan only the scope of the changed paths. *[default: False]*
* `--change STR`: Plan this active OpenSpec Change.
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos prove

```console
ethos prove [OPTIONS]
```

Produce proof readiness or one executed generic proof Attestation.

Each operation runs when exactly its flags are given:

- `proof.preview`: Preview the proof plan and its readiness without running a gate.
- `proof.execute` (`--execute`): Run the planned gates and issue the proof Attestation.
- `proof.run` (`--execute --full`): Run the full proof under the proof slot and issue its Attestation.
- `proof.readiness` (`--readiness --execute`): Run the readiness gates alone, without an Attestation.
- `proof.host` (`--host --execute`): Run the selected gates on this host, without proof authority.

**Parameters**:

* `--objective STR`: The objective the proof Attestation records. *[default: ethos proof]*
* `--scope STR`: The scope proved; any but `repository` is focused. *[default: repository]*
* `--execute`: Run the planned gates instead of previewing them. *[default: False]*
* `--gate STR...`: Run only this gate, a focused proof; repeat for more. *[default: ()]*
* `--full`: Run every gate under the repository's proof slot. *[default: False]*
* `--change STR`: Prove this active OpenSpec Change.
* `--expect-head STR`: The lane head the proof must observe.
* `--host`: Run the gates on this host, without proof authority. *[default: False]*
* `--probe`: Record this host's readiness boundary beside the plan. *[default: False]*
* `--readiness`: Run only the readiness gates, without an Attestation. *[default: False]*
* `--acceptance-purpose CHOICE`: What the proof accepts: `repository`, or a full `local-source` proof. *[choices: repository, local-source]* *[default: repository]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos land

```console
ethos land [OPTIONS]
```

Preview or apply candidate, accepted or release integration under current policy.

Each operation runs when exactly its flags are given:

- `land.preview`: Report whether the lane head can land on the candidate branch.
- `land.apply` (`--apply`): Land the lane head on the candidate branch.
- `land.closeout.preview` (`--closeout`): Report whether the accepted branch can advance to the candidate.
- `land.closeout.apply` (`--closeout --apply`): Advance the accepted branch to the candidate and rebind its worktrees.
- `land.release.preview` (`--release`): Report whether the accepted head can be released.
- `land.release.apply` (`--release --apply`): Release the accepted head under a signed tag.
- `land.retag.preview` (`--retag`): Stage the mapped re-tags and report their plan digest.
- `land.retag.apply` (`--retag --apply`): Move the release tags exactly as the previewed plan maps them.

**Parameters**:

* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the apply. *[default: False]*
* `--expect-head STR`: The head the operation expects: the lane head to land, the accepted head to close out, or the release source head.
* `--candidate-head STR`: The candidate head: the compare-and-swap target to land on, or what closeout audits.
* `--closeout`: Advance the accepted branch to the candidate. *[default: False]*
* `--identity-transition`: Admit the repository identity transition this integration carries. *[default: False]*
* `--release`: Release the accepted head. *[default: False]*
* `--release-head STR`: The release branch head that the release advances. *[default: ""]*
* `--release-base STR`: The base of a maintenance release. *[default: ""]*
* `--retag STR...`: Re-create this release tag; repeat for more. *[default: ()]*
* `--original-tag STR...`: The object a re-created tag named before, as `tag=object`; repeat for more. *[default: ()]*
* `--expect-plan-digest STR`: The digest of the previewed re-tag plan. *[default: ""]*
* `--independent-verification-receipt PATH`: The receipt of the independent verification that closeout requires.
* `--acceptance-purpose CHOICE`: What the landed proof accepts: `repository` or `local-source`. *[choices: repository, local-source]* *[default: repository]*
* `--change STR`: Integrate this active OpenSpec Change.
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos publish

```console
ethos publish [OPTIONS]
```

Report readiness or project one exact publication operation.

Each operation runs when exactly its flags are given:

- `publish.readiness`: Report local publication readiness.
- `publish.hosted.observe` (`--observe-hosted`): Report whether the head's hosted runs passed on every CI peer; with none, pass.
- `publish.probe` (`--ref`): Derive the exact publication request of each ref from the live peers.
- `publish.apply` (`--receipt --apply`): Apply a derived publication request to its peers.
- `publish.retire.probe` (`--retire --ref`): Derive the exact retirement request of each ref from the live peers.
- `publish.retire.apply` (`--retire --receipt --apply`): Retire the refs a derived retirement request names from its peers.
- `publish.rebuild.probe` (`--rebuild`): Report what each peer still lacks of a rebuilt history.
- `publish.rebuild.apply` (`--rebuild --apply`): Publish a rebuilt history into empty peers, its tags first.

**Parameters**:

* `--apply`: Apply the receipt's request to its peers. *[default: False]*
* `--authorize`: Authorize the apply. *[default: False]*
* `--expect-head STR`: The head the publication expects.
* `--probe-remote`: Probe the declared peers' current refs. *[default: False]*
* `--ref STR...`: Publish this full ref; repeat for more. *[default: ()]*
* `--peer STR...`: Publish only to this declared peer, not to every peer; repeat for more. *[default: ()]*
* `--receipt STR`: The derived publication request to apply.
* `--receipt-sha256 STR`: The SHA-256 of that request.
* `--retire`: Retire the refs from the peers instead of publishing them. *[default: False]*
* `--observe-hosted`: Read the hosted runs of the head on every CI peer. *[default: False]*
* `--rebuild STR`: Publish what this applied rebuild record rewrote.
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos adopt

```console
ethos adopt [OPTIONS]
```

Plan or apply ETHOS adoption for a repository, or preview and apply its exit.

Each operation runs when exactly its flags are given:

- `adopt.preview`: Plan the adoption of this repository.
- `adopt.apply` (`--apply`): Apply the previewed adoption.
- `adopt.runtime.preview` (`--select-runtime`): Plan the adoption with the selection of the repository's runtime.
- `adopt.runtime.apply` (`--select-runtime --apply`): Apply the previewed adoption and select the runtime.
- `adopt.create.preview` (`--create`): Plan the formation of a new repository.
- `adopt.create.apply` (`--create --apply`): Form the previewed repository.
- `adopt.evolve-starter.preview` (`--evolve-starter`): Propose a starter evolution; its changes apply through an owned Work Lane.
- `adopt.exit.preview` (`--exit`): Preview this repository's exit from ETHOS.
- `adopt.exit.apply` (`--exit --apply`): Apply exactly the previewed exit.

**Parameters**:

* `--create`: Form a new repository at `--root`. *[default: False]*
* `--evolve-starter`: Propose an evolution of the repository's starter. *[default: False]*
* `--purpose STR`: The project's purpose. *[default: ""]*
* `--starter STR`: The starter: `foundation` or `python-library`. *[default: ""]*
* `--author-name STR`: The first commit's author name. *[default: ""]*
* `--author-email STR`: The first commit's author email. *[default: ""]*
* `--signing-key STR`: The key that signs the first commit. *[default: ""]*
* `--trust-anchor STR`: The trust anchor that admits the signing key. *[default: ""]*
* `--signing-program STR`: The program that signs the first commit. *[default: ""]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the apply. *[default: False]*
* `--expect-head STR`: The repository head the operation expects.
* `--expect-plan-digest STR`: The digest of the previewed plan.
* `--select-runtime`: Also select the repository's immutable runtime. *[default: False]*
* `--exit`: Leave ETHOS: restore what adoption replaced. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos attestation

Record or query the sole Git-native Attestation set.

#### ethos attestation record

```console
ethos attestation record [OPTIONS] INPUT
```

Validate or issue one Attestation with its custody evidence, then exact-CAS union it.

Each operation runs when exactly its flags are given:

- `attestation.record.preview`: Validate one Attestation and report the union it would make.
- `attestation.record.apply` (`--apply`): Union one Attestation into the sole set by exact compare-and-swap.

**Parameters**:

* `INPUT, --input`: The canonical Attestation v2 JSON input file. **[required]**
* `--evidence STR...`: A file of custody bytes that a declared digest names; repeat for more. *[default: ()]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos attestation query

```console
ethos attestation query [OPTIONS]
```

Return exact matching Attestations without claiming effect authority.

Each operation runs when exactly its flags are given:

- `attestation.query`: Return the Attestations that match every given selector.

**Parameters**:

* `--id STR`: Match this Attestation ID. *[default: ""]*
* `--predicate STR`: Match this predicate. *[default: ""]*
* `--verifier STR`: Match this verifier. *[default: ""]*
* `--subject STR`: Match this subject. *[default: ""]*
* `--payload-kind STR`: Match this payload kind. *[default: ""]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos attestation release

```console
ethos attestation release --id STR [OPTIONS]
```

Release one open-predicate member and its unbound custody bytes by exact CAS.

Each operation runs when exactly its flags are given:

- `attestation.release.preview`: Report whether one member can be released.
- `attestation.release.apply` (`--apply`): Release one member and its unbound custody bytes by exact compare-and-swap.

**Parameters**:

* `--id STR`: The ID of the member to release. **[required]**
* `--reason STR`: Why the operation is requested. *[default: ""]*
* `--review-content`: Release another verifier's member as reviewed, with a reason. *[default: False]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos forge

Coordinates and jobs of the declared peers.

#### ethos forge target

```console
ethos forge target --peer STR [OPTIONS]
```

Read a declared peer's provider, web URL, repository path and API coordinates.

Each operation runs when exactly its flags are given:

- `forge.target`: Resolve the peer's coordinates from the declaration and the local remote.

**Parameters**:

* `--peer STR`: The declared peer. **[required]**
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos forge job

Read or retry one job of a declared GitLab peer.

**Commands**:

* [`retry`](#ethos-forge-job-retry): Judge or post the one retry of a failed or canceled GitLab job.
* [`show`](#ethos-forge-job-show): Read one job of a declared GitLab peer by its id.

##### ethos forge job show

```console
ethos forge job show --peer STR --job INT [OPTIONS]
```

Read one job of a declared GitLab peer by its id.

Each operation runs when exactly its flags are given:

- `forge.job.show`: Read the job's status word, commit and pipeline.

**Parameters**:

* `--peer STR`: The declared peer. **[required]**
* `--job INT`: The job's id on the peer. **[required]**
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos forge job retry

```console
ethos forge job retry --peer STR --job INT --expect-head STR [OPTIONS]
```

Judge or post the one retry of a failed or canceled GitLab job.

Each operation runs when exactly its flags are given:

- `forge.job.retry.probe`: Report whether the job may be retried, and write nothing.
- `forge.job.retry.apply` (`--apply`): Record the request, post the retry once and record its outcome.

**Parameters**:

* `--peer STR`: The declared peer. **[required]**
* `--job INT`: The job's id on the peer. **[required]**
* `--expect-head STR`: The commit that the job has to belong to. **[required]**
* `--apply`: Post the retry instead of judging it. *[default: False]*
* `--authorize`: Authorize the retry. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos host

Admit heavy local work through the host's one queue.

#### ethos host run

```console
ethos host run [OPTIONS] [ARGS]
```

Run COMMAND when the host admits it, with its worker cap, and exit with its status.

Each operation runs when exactly its flags are given:

- `host.run`: Run the command once the host admits it, then exit with the command's status.

**Parameters**:

* `COMMAND, --command`: The command to run, after `--`. *[default: ()]*
* `--wait FLOAT`: Seconds to wait for admission, in total.
* `--work STR`: The directory of build/runtime/work that this run owns.
* `--root PATH`:
* `--json`: *[default: False]*

#### ethos host status

```console
ethos host status [OPTIONS]
```

List this host's declaration, its load and every live ticket in arrival order.

Each operation runs when exactly its flags are given:

- `host.status`: Read the declaration and the queue, and check the guests' CPUs against it.

**Parameters**:

* `--guest-cpus INT`: The guests' virtual CPU count to check against the reservation.
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos hook

Hook admission and guard reports.

#### ethos hook admit

```console
ethos hook admit [OPTIONS] LAYER [ARGS]
```

Evaluate hook-time write admission before a host mutates tracked files.

Each operation runs when exactly its flags are given:

- `hook.admit`: Report whether the host may go on at its layer.

**Parameters**:

* `LAYER, --layer`: The hook layer: context, pre-tool, pre-run, post-write, git, ci. **[required]**
* `PATHS, --paths`: The paths the host would write, relative to the root. *[default: ()]*
* `--command STR`: The shell command that a `pre-run` host would run. *[default: ""]*
* `--editor-root STR`: The worktree that the editor writes in.
* `--expected-root STR`: The root that a `context` host expects.
* `--require-editor-root`: Refuse a write unless the editor root is the bound root. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos hook commit-range

```console
ethos hook commit-range --target-ref STR --proposed-head STR --remote-head STR --remote STR [OPTIONS]
```

Evaluate commit policy over one exact range, or check it for a protected peer.

Each operation runs when exactly its flags are given:

- `hook.commit-range`: Report what the range introduces under the selected check.
- `hook.commit-range.fetch` (`--fetch-remote-head`): Report what the range introduces, fetching an absent remote-head object first.

**Parameters**:

* `--target-ref STR`: The full ref that the push updates. **[required]**
* `--proposed-head STR`: The object that the ref would point at. **[required]**
* `--remote-head STR`: The object that the remote's ref points at, or zero. **[required]**
* `--remote STR`: The name of the remote that the push goes to. **[required]**
* `--trusted-baseline STR`: The commit whose policy judges a new ref's range. *[default: ""]*
* `--check CHOICE`: Check the commit policy, or the identity of a protected peer in CI. *[choices: policy, peer-identity]* *[default: policy]*
* `--fetch-remote-head`: Fetch the exact remote-head object from the remote when it is absent locally. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos hook ref-update

```console
ethos hook ref-update --target-ref STR --proposed-head STR --remote-head STR --remote STR [OPTIONS]
```

Observe exact ref-role, introduced-range and OpenSpec obligations without host state.

Each operation runs when exactly its flags are given:

- `hook.ref-update`: Report the obligations of one ref update.

**Parameters**:

* `--target-ref STR`: The full ref that the push updates. **[required]**
* `--proposed-head STR`: The object that the ref would point at. **[required]**
* `--remote-head STR`: The object that the remote's ref points at, or zero. **[required]**
* `--remote STR`: The name of the remote that the push goes to. **[required]**
* `--trusted-baseline STR`: The commit whose policy judges a new ref's range. *[default: ""]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos hook ref-transaction

```console
ethos hook ref-transaction [OPTIONS] REF-NAME OLD-VALUE NEW-VALUE
```

Evaluate a local ref update before Git commits it to the ref store.

Each operation runs when exactly its flags are given:

- `hook.ref-transaction`: Report whether the ref may move; an accepted branch moves only through landing.

**Parameters**:

* `REF-NAME, --ref-name`: The full ref that the transaction moves. **[required]**
* `OLD-VALUE, --old-value`: The object that the ref points at, or zero. **[required]**
* `NEW-VALUE, --new-value`: The object that the ref would point at, or zero. **[required]**
* `--phase STR`: The transaction phase that the hook runs in. *[default: prepared]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos hook bind-trust

```console
ethos hook bind-trust [OPTIONS]
```

Bind the commit trust that an operator supplies to the checkout's local Git config.

Each operation runs when exactly its flags are given:

- `hook.bind-trust.preview`: Report the anchor that the one supplied trust input would bind, writing nothing.
- `hook.bind-trust.apply` (`--apply`): Bind the anchor as the local `gpg.ssh.allowedSignersFile` and read it back.

**Parameters**:

* `--anchor STR`: A protected allowed-signers file outside the checkout. *[default: ""]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos hook install

```console
ethos hook install [OPTIONS]
```

Converge the repository-family hook runtime through Git-common activation.

Each operation runs when exactly its flags are given:

- `hook.install`: Install and activate the hook runtime.
- `hook.install.reset-state` (`--reset-state`): Reset the local state of another shape, then install the hook runtime.

**Parameters**:

* `--runtime STR`: An installed ETHOS runtime to activate.
* `--reason STR`: Why a lane selects a release other than the accepted pin. *[default: ""]*
* `--reset-state`: Reset local state of another shape; needs authorizing. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos hook retire-supply

```console
ethos hook retire-supply [OPTIONS]
```

Preview the consumer records whose repository path is absent; release a plan.

Each operation runs when exactly its flags are given:

- `hook.retire-supply.preview`: Plan the release of the consumer records whose repository path is absent.
- `hook.retire-supply.apply` (`--apply`): Release exactly the planned records, recording each scanned consumer that names one.

**Parameters**:

* `--scan STR...`: A root of repositories that may name an installation. *[default: ()]*
* `--expect-plan STR`: The digest of the previewed plan to apply. *[default: ""]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos hook retire-records

```console
ethos hook retire-records [OPTIONS]
```

Preview which store records may retire and write the plan; apply an approved plan.

Each operation runs when exactly its flags are given:

- `hook.retire-records.preview`: Plan the retirement of every owned, unnamed record older than its floor.
- `hook.retire-records.apply` (`--apply`): Delete the planned records that a fresh scan still selects, and receipt the run.

**Parameters**:

* `--expect-plan STR`: The digest of the previewed plan to apply. *[default: ""]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos lane

Work Lane lifecycle and write admission. These names carry no compatibility promise in 0.2.0; the next_action a result names is the supported way to continue.

#### ethos lane status

```console
ethos lane status [OPTIONS]
```

Inspect Work Lane topology and foreign lanes.

Each operation runs when exactly its flags are given:

- `lane.status`: Report the lane topology, its foreign lanes and the next coordination step.

**Parameters**:

* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane housekeeping

```console
ethos lane housekeeping [OPTIONS]
```

Remove only clean detached worktrees below controlled temporary roots.

Each operation runs when exactly its flags are given:

- `lane.housekeeping.preview`: Inventory the detached worktrees below the controlled temporary roots.
- `lane.housekeeping.apply` (`--apply`): Remove the clean detached worktrees that are still as the inventory found them.

**Parameters**:

* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane candidate

```console
ethos lane candidate [OPTIONS]
```

Bootstrap, inspect, refresh, or materialize the local candidate train.

Each operation runs when exactly its flags are given:

- `lane.candidate.preview`: Report the candidate worktree that a bootstrap would create.
- `lane.candidate.apply` (`--apply`): Create the candidate worktree at the expected head.
- `lane.candidate.refresh.preview` (`--refresh-from-accepted`): Report whether the candidate can refresh from the accepted head.
- `lane.candidate.refresh.apply` (`--refresh-from-accepted --apply`): Move the candidate to the accepted head; dropping its own commits needs confirming.
- `lane.candidate.materialize.preview` (`--materialize`): Admit a retained candidate projection and report its state digest.
- `lane.candidate.materialize.apply` (`--materialize --apply`): Materialize the retained projection in the candidate worktree at the exact state.

**Parameters**:

* `--path STR`: The candidate worktree to create, by default the policy's.
* `--expect-head STR`: The head the operation compares before it acts.
* `--refresh-from-accepted`: Refresh the candidate from the accepted head. *[default: False]*
* `--materialize`: Materialize a retained candidate projection. *[default: False]*
* `--preserved-preimage STR`: The retained commit whose projection to admit. *[default: ""]*
* `--retention-ref STR`: The ref that retains the preserved commit. *[default: ""]*
* `--reason STR`: Why the operation is requested. *[default: ""]*
* `--expect-state STR`: The state digest that the preview reported.
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--confirm-irreversible`: Confirm dropping candidate commits accepted lacks. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane prewrite

```console
ethos lane prewrite [OPTIONS] PATHS
```

Check exact worktree or index write admission without applying it.

Each operation runs when exactly its flags are given:

- `lane.prewrite`: Report whether the paths may be written, and the recovery when they may not.

**Parameters**:

* `PATHS, --paths`: The paths to write, relative to the root. **[required]**
* `--editor-root STR`: The worktree that the editor writes in.
* `--require-editor-root`: Refuse a write unless the editor root is the bound root. *[default: False]*
* `--patch STR`: A file holding the patch, or `-` for standard input.
* `--target CHOICE`: Admit a worktree or index write. *[choices: worktree, index]* *[default: worktree]*
* `--change STR`: The OpenSpec Change the operation serves.
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane start

```console
ethos lane start --holder-ref STR [OPTIONS] NAME
```

Start an owned Work Lane and acquire a local lease.

Each operation runs when exactly its flags are given:

- `lane.start.preview`: Report the lane, worktree and lease that a start would create or resume.
- `lane.start.apply` (`--apply`): Create or resume the lane's branch and worktree and acquire its lease.

**Parameters**:

* `NAME, --name`: The lane's name. **[required]**
* `--path STR`: The worktree to create, by default the policy's.
* `--base STR`: The exact commit to start from, by default the candidate.
* `--holder-ref STR`: The holder of the lane's lease, such as `agent:<id>`. **[required]**
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane refresh-base

```console
ethos lane refresh-base [OPTIONS]
```

Refresh the current Work Lane onto the configured candidate branch.

Each operation runs when exactly its flags are given:

- `lane.refresh-base.preview`: Report the refresh, or the merge step, and the exact request that applies it.
- `lane.refresh-base.apply` (`--apply`): Rebase the lane onto its base, or take the merge step, at the expected head.

**Parameters**:

* `--expect-head STR`: The head the operation compares before it acts.
* `--strategy CHOICE`: Rebase onto the base, or merge. *[choices: rebase, merge]* *[default: rebase]*
* `--source-ref STR`: The ref to merge instead of the candidate.
* `--mode CHOICE`: The merge step: inspect, start, continue or abort. *[choices: inspect, start, continue, abort]* *[default: inspect]*
* `--expect-state STR`: The state digest that the preview reported.
* `--subject STR`: The subject of the commit the operation writes.
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane archive-change

```console
ethos lane archive-change --change STR --expect-head STR [OPTIONS]
```

Archive one completed Change, or with --compensate return its unlanded archive.

Each operation runs when exactly its flags are given:

- `lane.archive-change.preview`: Report whether the Change can be archived, or its archive returned.
- `lane.archive-change.apply` (`--apply`): Archive the Change, or return its archive, in one commit at the expected head.

**Parameters**:

* `--change STR`: The OpenSpec Change the operation serves. **[required]**
* `--expect-head STR`: The head the operation compares before it acts. **[required]**
* `--subject STR`: The subject of the commit the operation writes.
* `--compensate`: Return the Change's unlanded archive instead. *[default: False]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane project

```console
ethos lane project [OPTIONS]
```

Generate every declared native projection without requiring a product checkout.

Each operation runs when exactly its flags are given:

- `lane.project.preview`: Report the projection patch, or with `--check` refuse its drift.
- `lane.project.apply` (`--apply`): Write the previewed projection patch after exact prewrite admission.

**Parameters**:

* `--check`: Report drift as a failure, writing nothing. *[default: False]*
* `--expect-head STR`: The head the operation compares before it acts.
* `--patch STR`: The previewed patch file that an apply admits.
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane format

```console
ethos lane format [OPTIONS] [ARGS]
```

Prepare all postimages without writes, or apply them after exact native admission.

Each operation runs when exactly its flags are given:

- `lane.format.preview`: Report the formatted postimages, or with `--check` refuse their drift.
- `lane.format.apply` (`--apply`): Write the formatted postimages after exact prewrite admission.

**Parameters**:

* `PATHS, --paths`: The sources to format; none selects every source. *[default: ()]*
* `--check`: Report drift as a failure, writing nothing. *[default: False]*
* `--expect-head STR`: The head the operation compares before it acts.
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane repair-paradigm

```console
ethos lane repair-paradigm [OPTIONS]
```

Preview or apply the deterministic repairs of repository paradigm gaps.

Each operation runs when exactly its flags are given:

- `lane.repair-paradigm.preview`: Plan the repairs of the repository's paradigm gaps.
- `lane.repair-paradigm.apply` (`--apply`): Write the planned repairs after exact-path prewrite admission.

**Parameters**:

* `--pin`: Also declare the invoking release as the repository's ETHOS selection. *[default: False]*
* `--fill STR...`: A reporting obligation whose derivable repair is also planned; repeat for more. *[default: ()]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane upgrade-from

```console
ethos lane upgrade-from [OPTIONS]
```

Derive the releases that this release upgrades from, from the host's subjects.

Each operation runs when exactly its flags are given:

- `lane.upgrade-from`: Read each subject's accepted pin and selection, and compare the binding's record.

**Parameters**:

* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane trust-commit-signer

```console
ethos lane trust-commit-signer --target-commit STR --expected-anchor-sha256 STR [OPTIONS]
```

Authorize Git's configured signer for one exact signed commit.

Each operation runs when exactly its flags are given:

- `lane.trust-commit-signer.preview`: Report whether the signer verifies the commit and the anchor it would extend.
- `lane.trust-commit-signer.apply` (`--apply`): Add the signer to the commit trust anchor by exact compare.

**Parameters**:

* `--target-commit STR`: The signed commit whose signer to authorize. **[required]**
* `--expected-anchor-sha256 STR`: The SHA-256 of the trust anchor it extends. **[required]**
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane repair-signature

```console
ethos lane repair-signature [OPTIONS]
```

Repair accepted signatures or selected historical identities with verified originals.

Each operation runs when exactly its flags are given:

- `lane.repair-signature.census` (`--census`): Count trailers and peer identity forms by ref class, with no record and no key.
- `lane.repair-signature.rebuild.preview` (`--rebuild`): Report a history rebuild's readiness by count and fixed gap, writing nothing.
- `lane.repair-signature.rebuild.apply` (`--rebuild --apply`): Rewrite the declared history, keep its originals and move every declared ref.
- `lane.repair-signature.rollback.preview` (`--rebuild --rollback`): Report whether every ref and peer still stands where the rebuild can be undone.
- `lane.repair-signature.rollback.apply` (`--rebuild --rollback --apply`): Move every declared ref back to its original in one recorded transaction.
- `lane.repair-signature.preview`: Observe the repair, or recover a partial one, and name the request that applies it.
- `lane.repair-signature.apply` (`--apply`): Rewrite the accepted history as previewed, keeping the verified originals.

**Parameters**:

* `--expect-head STR`: The head the operation compares before it acts.
* `--corrections PATH`: A JSON file of the identity corrections to make.
* `--corrections-sha256 STR`: The SHA-256 of the corrections the preview read. *[default: ""]*
* `--reason STR`: Why the operation is requested. *[default: ""]*
* `--backup PATH`: Where the verified originals are kept.
* `--rebuild PATH`: The `rebuild.toml` of the Change that authorizes it.
* `--key-stdin`: Read the rebuild key from standard input. *[default: False]*
* `--rollback`: Undo the applied rebuild that the record names. *[default: False]*
* `--census`: Count trailers and identity forms by ref class, with no record or key. *[default: False]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane restore-accepted

```console
ethos lane restore-accepted [OPTIONS]
```

Return the accepted ref to its latest attested head through recorded evidence.

Each operation runs when exactly its flags are given:

- `lane.restore-accepted.preview`: Name the latest attested accepted head a restore returns to, writing nothing.
- `lane.restore-accepted.apply` (`--apply`): Restore the accepted ref through the recorded restore and name the next proof.

**Parameters**:

* `--expect-head STR`: The head the operation compares before it acts.
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane redact

Redact protected peer identity in a lane's records.

**Commands**:

* [`private-addresses`](#ethos-lane-redact-private-addresses): Preview the occurrences without a key; apply or verify with the key on stdin.

##### ethos lane redact private-addresses

```console
ethos lane redact private-addresses [OPTIONS]
```

Preview the occurrences without a key; apply or verify with the key on stdin.

Each operation runs when exactly its flags are given:

- `lane.redact.private-addresses.preview`: List each occurrence's file, line and form, and whether it lies in the roots.
- `lane.redact.private-addresses.apply` (`--apply`): Write markers and numbers in the effective roots under the lane's prewrite.
- `lane.redact.private-addresses.verify` (`--verify`): Re-derive a head's markers and numbers from its base and record the Attestation.

**Parameters**:

* `--key-stdin`: Read the key from standard input. *[default: False]*
* `--expect-head STR`: The head the operation compares before it acts.
* `--base STR`: The revision a verify re-derives the redaction from. *[default: ""]*
* `--head STR`: The redacted revision that a verify checks. *[default: ""]*
* `--rotate`: Accept a key of another generation than the last recorded one. *[default: False]*
* `--verify`: Verify a redaction and record its Attestation. *[default: False]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane retire

Bounded Work Lane retirement lifecycle.

**Commands**:

* [`abandon`](#ethos-lane-retire-abandon): Derive or apply exact abandonment of divergent history or reviewed content.
* [`absorbed-ref`](#ethos-lane-retire-absorbed-ref): Retire one exact unlinked local topic ref absorbed by accepted truth, clearing its expired Lease row.
* [`landed`](#ethos-lane-retire-landed): Retire an explicitly selected clean topic worktree absorbed by accepted truth.
* [`recover`](#ethos-lane-retire-recover): Resume one exact partial retirement from its immutable receipt.
* [`superseded`](#ethos-lane-retire-superseded): Retire absorbed work, or derive exact receipt-bound retained-topic retirement.

##### ethos lane retire abandon

```console
ethos lane retire abandon [OPTIONS]
```

Derive or apply exact abandonment of divergent history or reviewed content.

Each operation runs when exactly its flags are given:

- `lane.retire.abandon.preview`: Derive and keep the abandonment's receipt for a person to review.
- `lane.retire.abandon.apply` (`--apply`): Refuse to abandon anything without the receipt that a derivation keeps.
- `lane.retire.abandon.receipt.preview` (`--receipt`): Report what the receipt abandons and the effects that remain.
- `lane.retire.abandon.receipt.apply` (`--receipt --apply`): Delete the worktree, ref and Lease that the receipt binds, or resume their deletion.

**Parameters**:

* `--branch STR`: The branch to retire.
* `--path STR`: A detached worktree to review instead of a branch. *[default: ""]*
* `--reason-code STR`: The reason's code, such as `content-review`. *[default: ""]*
* `--reason STR`: Why the operation is requested. *[default: ""]*
* `--review-content`: Inventory content and index for review before retirement. *[default: False]*
* `--receipt STR`: The immutable receipt to run.
* `--receipt-sha256 STR`: The receipt's SHA-256.
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane retire recover

```console
ethos lane retire recover --receipt STR --receipt-sha256 STR [OPTIONS]
```

Resume one exact partial retirement from its immutable receipt.

Each operation runs when exactly its flags are given:

- `lane.retire.recover.preview`: Report the receipt's completed and remaining effects.
- `lane.retire.recover.apply` (`--apply`): Take the receipt's remaining effects at the coordinates it binds.

**Parameters**:

* `--receipt STR`: The immutable receipt to run. **[required]**
* `--receipt-sha256 STR`: The receipt's SHA-256. **[required]**
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane retire absorbed-ref

```console
ethos lane retire absorbed-ref --branch STR --expect-head STR --accepted-head STR [OPTIONS]
```

Retire one exact unlinked local topic ref absorbed by accepted truth, clearing its expired Lease row.

Each operation runs when exactly its flags are given:

- `lane.retire.absorbed-ref.preview`: Report whether accepted truth absorbed the ref and the exact deletion that applies it.
- `lane.retire.absorbed-ref.apply` (`--apply`): Delete the ref at the expected head once its deletion is confirmed irreversible.

**Parameters**:

* `--branch STR`: The branch to retire. **[required]**
* `--expect-head STR`: The head the operation compares before it acts. **[required]**
* `--accepted-head STR`: The accepted head that absorbed the ref. **[required]**
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--confirm-irreversible`: Confirm that deleting the ref cannot be undone. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane retire superseded

```console
ethos lane retire superseded [OPTIONS]
```

Retire absorbed work, or derive exact receipt-bound retained-topic retirement.

Each operation runs when exactly its flags are given:

- `lane.retire.superseded.preview`: Report the retirement, or derive the receipt that retains the topic's history.
- `lane.retire.superseded.apply` (`--apply`): Remove the lane's worktree, ref and Lease once its successor absorbed it.

**Parameters**:

* `--branch STR`: The branch to retire.
* `--path STR`: The lane's worktree.
* `--expect-head STR`: The head the operation compares before it acts.
* `--absorbed-by STR`: Accepted/successor OID, or refs/heads/<topic> to retain. *[default: ""]*
* `--reason STR`: Why the operation is requested. *[default: ""]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane retire landed

```console
ethos lane retire landed [OPTIONS]
```

Retire an explicitly selected clean topic worktree absorbed by accepted truth.

Each operation runs when exactly its flags are given:

- `lane.retire.landed.preview`: Report the landed lanes and whether the selected one can retire.
- `lane.retire.landed.apply` (`--apply`): Remove the selected lane's worktree, ref and Lease at the expected head.

**Parameters**:

* `--branch STR`: The branch to retire.
* `--expect-head STR`: The head the operation compares before it acts.
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane lease

Generation-bound local Lane Lease lifecycle.

**Commands**:

* [`reacquire`](#ethos-lane-lease-reacquire): Derive or acquire missing coordination without changing retained content.
* [`rebind`](#ethos-lane-lease-rebind): Record the caller's identity on one unbound Lease generation of its own lane.
* [`renew`](#ethos-lane-lease-renew): Renew one exact unexpired local Lease generation; a preview reads the current one.
* [`resume`](#ethos-lane-lease-resume): Resume an expired Lease for the same holder and generation; a preview reads it.
* [`revoke`](#ethos-lane-lease-revoke): Delete one exact expired Lease row whose Work Lane ref is absent.
* [`takeover`](#ethos-lane-lease-takeover): Apply one accepted exact-CAS Lease takeover.

##### ethos lane lease renew

```console
ethos lane lease renew [OPTIONS]
```

Renew one exact unexpired local Lease generation; a preview reads the current one.

Each operation runs when exactly its flags are given:

- `lane.lease.renew.preview`: Report the renewal of the given or current Lease and the request that applies it.
- `lane.lease.renew.apply` (`--apply`): Renew the Lease by exact compare of its four coordinates.

**Parameters**:

* `--generation INT`: The Lease generation that the holder saw.
* `--expires-at STR`: The expiry of that generation.
* `--branch STR`: The Work Lane's branch.
* `--holder-ref STR`: The holder of that generation, such as `agent:<id>`.
* `--ttl-seconds INT`: How long the next generation lasts, in seconds. *[default: 86400]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane lease resume

```console
ethos lane lease resume [OPTIONS]
```

Resume an expired Lease for the same holder and generation; a preview reads it.

Each operation runs when exactly its flags are given:

- `lane.lease.resume.preview`: Report the resumption of the given or current Lease and the request that applies it.
- `lane.lease.resume.apply` (`--apply`): Resume the expired Lease by exact compare of its four coordinates.

**Parameters**:

* `--generation INT`: The Lease generation that the holder saw.
* `--expires-at STR`: The expiry of that generation.
* `--branch STR`: The Work Lane's branch.
* `--holder-ref STR`: The holder of that generation, such as `agent:<id>`.
* `--ttl-seconds INT`: How long the next generation lasts, in seconds. *[default: 86400]*
* `--contrary-decision-present`: A decision contrary to resuming is present. *[default: False]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane lease reacquire

```console
ethos lane lease reacquire --path PATH --holder-ref STR [OPTIONS]
```

Derive or acquire missing coordination without changing retained content.

Each operation runs when exactly its flags are given:

- `lane.lease.reacquire.preview`: Derive the missing Lease's coordinates and the exact request that acquires it.
- `lane.lease.reacquire.apply` (`--apply`): Acquire the Lease at the derived coordinates and record its Attestation.

**Parameters**:

* `--path PATH`: The Work Lane's worktree. **[required]**
* `--holder-ref STR`: The holder to acquire the Lease for. **[required]**
* `--expect-head STR`: The head the operation compares before it acts.
* `--expect-snapshot STR`: The coordinates' digest that the preview reported. *[default: ""]*
* `--expires-at STR`: The expiry that the preview reported. *[default: ""]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane lease takeover

```console
ethos lane lease takeover --branch STR --source-holder-ref STR --target-holder-ref STR --generation INT --expires-at STR --source-state CHOICE --authorization PATH [OPTIONS]
```

Apply one accepted exact-CAS Lease takeover.

Each operation runs when exactly its flags are given:

- `lane.lease.takeover.preview`: Report whether the accepted authorization admits the takeover.
- `lane.lease.takeover.apply` (`--apply`): Move the Lease to the target holder by exact compare and record its Attestation.

**Parameters**:

* `--branch STR`: The Work Lane's branch. **[required]**
* `--source-holder-ref STR`: The holder the Lease moves from. **[required]**
* `--target-holder-ref STR`: The holder the Lease moves to. **[required]**
* `--generation INT`: The Lease generation that the holder saw. **[required]**
* `--expires-at STR`: The expiry of that generation. **[required]**
* `--source-state CHOICE`: The source's end state. **[required]** *[choices: quiesced, source_lost]*
* `--authorization PATH`: The accepted Attestation that authorizes the takeover. **[required]**
* `--ttl-seconds INT`: How long the next generation lasts, in seconds. *[default: 86400]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane lease rebind

```console
ethos lane lease rebind [OPTIONS]
```

Record the caller's identity on one unbound Lease generation of its own lane.

Each operation runs when exactly its flags are given:

- `lane.lease.rebind.preview`: Report the unbound generation and the exact authorized request that rebinds it.
- `lane.lease.rebind.apply` (`--apply`): Record the minting process's binding on the unbound generation by exact compare.

**Parameters**:

* `--generation INT`: The Lease generation that the holder saw.
* `--expires-at STR`: The expiry of that generation.
* `--branch STR`: The Work Lane's branch.
* `--holder-ref STR`: The holder of that generation, such as `agent:<id>`.
* `--authorize`: Authorize the selected operation. *[default: False]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane lease revoke

```console
ethos lane lease revoke --branch STR --holder-ref STR --generation INT --expires-at STR [OPTIONS]
```

Delete one exact expired Lease row whose Work Lane ref is absent.

Each operation runs when exactly its flags are given:

- `lane.lease.revoke.preview`: Report whether the expired Lease row has no lane ref, and its revoking request.
- `lane.lease.revoke.apply` (`--apply`): Delete the exact expired Lease row by compare of its four coordinates.

**Parameters**:

* `--branch STR`: The Work Lane's branch. **[required]**
* `--holder-ref STR`: The holder of that generation, such as `agent:<id>`. **[required]**
* `--generation INT`: The Lease generation that the holder saw. **[required]**
* `--expires-at STR`: The expiry of that generation. **[required]**
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

#### ethos lane handoff

Local and cross-host Work Lane handoff.

**Commands**:

* [`export`](#ethos-lane-handoff-export): Export content-addressed Git/context state for another common directory.
* [`import`](#ethos-lane-handoff-import): Import a verified package and create destination-local coordination.
* [`revoke-source`](#ethos-lane-handoff-revoke-source): Revoke the exact source Lease after destination acknowledgement.
* [`transfer`](#ethos-lane-handoff-transfer): Transfer one exact local Lease generation to a new holder.

##### ethos lane handoff transfer

```console
ethos lane handoff transfer --generation INT --expires-at STR --branch STR --holder-ref STR --target-holder-ref STR [OPTIONS]
```

Transfer one exact local Lease generation to a new holder.

Each operation runs when exactly its flags are given:

- `lane.handoff.transfer.preview`: Report whether the Lease generation can move to the target holder.
- `lane.handoff.transfer.apply` (`--apply`): Move the Lease generation to the target holder by exact compare.

**Parameters**:

* `--generation INT`: The Lease generation that the holder saw. **[required]**
* `--expires-at STR`: The expiry of that generation. **[required]**
* `--branch STR`: The Work Lane's branch. **[required]**
* `--holder-ref STR`: The holder of that generation, such as `agent:<id>`. **[required]**
* `--target-holder-ref STR`: The holder the Lease moves to. **[required]**
* `--ttl-seconds INT`: How long the next generation lasts, in seconds. *[default: 86400]*
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane handoff export

```console
ethos lane handoff export --generation INT --expires-at STR --branch STR --holder-ref STR --target-holder-ref STR --expect-head STR [OPTIONS]
```

Export content-addressed Git/context state for another common directory.

Each operation runs when exactly its flags are given:

- `lane.handoff.export.preview`: Report whether the clean lane at the expected head can be packaged for the target.
- `lane.handoff.export.apply` (`--apply`): Write the content-addressed package of the lane's Git and context state.

**Parameters**:

* `--generation INT`: The Lease generation that the holder saw. **[required]**
* `--expires-at STR`: The expiry of that generation. **[required]**
* `--branch STR`: The Work Lane's branch. **[required]**
* `--holder-ref STR`: The holder of that generation, such as `agent:<id>`. **[required]**
* `--target-holder-ref STR`: The holder the Lease moves to. **[required]**
* `--expect-head STR`: The head the operation compares before it acts. **[required]**
* `--context-text STR`: The context the destination resumes from. *[default: ""]*
* `--context-file STR`: A file holding that context instead.
* `--output-root STR`: Where the package is written.
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane handoff import

```console
ethos lane handoff import --package STR --target-holder-ref STR [OPTIONS]
```

Import a verified package and create destination-local coordination.

Each operation runs when exactly its flags are given:

- `lane.handoff.import.preview`: Verify the package and report the coordination its import would create.
- `lane.handoff.import.apply` (`--apply`): Create the lane's ref, worktree and Lease from the package, and acknowledge it.

**Parameters**:

* `--package STR`: The handoff package directory. **[required]**
* `--target-holder-ref STR`: The destination's holder, as the package names it. **[required]**
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

##### ethos lane handoff revoke-source

```console
ethos lane handoff revoke-source --generation INT --expires-at STR --package STR --acknowledgement STR --holder-ref STR --expect-head STR [OPTIONS]
```

Revoke the exact source Lease after destination acknowledgement.

Each operation runs when exactly its flags are given:

- `lane.handoff.revoke-source.preview`: Report whether the destination's acknowledgement admits revoking the source Lease.
- `lane.handoff.revoke-source.apply` (`--apply`): Revoke the source Lease by exact compare.

**Parameters**:

* `--generation INT`: The Lease generation that the holder saw. **[required]**
* `--expires-at STR`: The expiry of that generation. **[required]**
* `--package STR`: The handoff package directory. **[required]**
* `--acknowledgement STR`: The destination's acknowledgement of the package. **[required]**
* `--holder-ref STR`: The holder of that generation, such as `agent:<id>`. **[required]**
* `--expect-head STR`: The head the operation compares before it acts. **[required]**
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*

### ethos release

Accept a published release on the releasing host.

#### ethos release accept

```console
ethos release accept --checksums PATH [OPTIONS]
```

Accept the installed release as this repository's accepted release identity.

Each operation runs when exactly its flags are given:

- `release.accept.preview`: Report whether the installed release can be accepted.
- `release.accept.apply` (`--apply`): Store the installed release's wheel and record its accepted identity once.

**Parameters**:

* `--checksums PATH`: The release's `SHA256SUMS` file. **[required]**
* `--apply`: Apply the selected operation instead of previewing it. *[default: False]*
* `--root PATH`:
* `--actor STR`: The executor's own identity, such as `agent:<id>`; `ETHOS_ACTOR` is the fallback.
* `--json`: *[default: False]*
