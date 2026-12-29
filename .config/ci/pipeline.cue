package ci

import (
	"encoding/json"
	"list"
	"strings"
)

// Native gate and Node declarations remain owners of their respective facts.
// The compiler supplies exact inputs; there is no second gate list in this model.
_inputs: {
	gate_registry: {
		gates: [#Gate, ...#Gate]
		proof_sets: full: [string, ...string]
		...
	}
	mise: {tools: {node: string, uv: string, ...}, ...}
}
#Gate:    {id: string, depends_on: *[] | [...string], timeout_seconds: *0 | int, ...}
_gateIDs: [for gate in _inputs.gate_registry.gates {gate.id}]
let githubView = github
let gitlabView = gitlab
let githubSourceSHA = "${{ github.event.pull_request.head.sha || github.sha }}"

// Bootstrap leaves the environment complete. An implicit re-sync would rebuild the editable
// project, and offline its isolated build cannot resolve the project's build requirements.
let offlineRun = "uv run --frozen --offline --no-sync"
let sourceCLI = "\(offlineRun) python -B -I -m ethos.cli"

// A job binds the commit trust that its operator supplies before any commit range is admitted.
let bindTrust = "python -B -I -m ethos.cli hook bind-trust --apply --root . --json"

// npm runs from the locked Node supply: the archive seed installs once, then the lock owns npm.
let nativeNpm = "python -B -m tools.ci.toolchain.npm"
let supplyDockerfile = ".config/ci/supply/Dockerfile"
let supplyImage = "ghcr.io/hengyangds/ethos-ci-supply:${{ github.sha }}"
let gitlabImage = "ghcr.io/hengyangds/ethos-ci-supply@sha256:e155c7371ee3dea66c04367b8e31f89214d3c4d37bd26a6a9bc527a07d7c7d08"

// The commit the bound image was built from; the CI projection check compares its manifest inputs.
let gitlabImageSource = "41581210ec316dbd482a3247cd1565cecabb3e91"

// Commit-scoped GitLab jobs verify a commit once: a main push at dev's commit leaves them to
// the dev pipeline of the same commit, while commit-policy still admits every pushed ref.
let commitScopedRules = [{
	if: "$CI_COMMIT_BRANCH == \"main\""
	changes: {
		paths:      ["**/*"]
		compare_to: "refs/heads/dev"
	}
}, {
	if:   "$CI_COMMIT_BRANCH == \"main\""
	when: "never"
}, {
	when: "on_success"
}]

// GitLab's role by event. A ref that ETHOS publishes to both Forges gets its full set once, on
// GitHub, so a dev or proposal push runs admission and conformance here. The full set stays for
// what GitHub does not verify: a merge request, a main whose tree differs from dev, a batch head
// that the release lane's owner qualifies before its tag, and the drift schedule.
let scheduled = "$CI_PIPELINE_SOURCE == \"schedule\""
let batchHead = "($CI_PIPELINE_SOURCE == \"web\" || $CI_PIPELINE_SOURCE == \"api\") && $CI_COMMIT_BRANCH =~ /^proposal\\/.+$/"
let conformanceRules = list.Concat([[{if: scheduled}], commitScopedRules])
let fullSetRules = [{
	if: scheduled
}, {
	if: "$CI_PIPELINE_SOURCE == \"merge_request_event\""
}, {
	if: batchHead
}, commitScopedRules[0], {
	when: "never"
}]

// One bootstrap order for every Linux job: build-only dependencies make the editable source
// installable without build isolation, then the native tools, the npm seed, fixtures and trust.
let bootstrapCommands = {
	offline:   string
	isolation: string
	run:       string
	tools:     string
	npm:       string
	out: [
		"uv sync --locked\(offline) --no-install-project --group dev",
		"uv sync --locked\(offline)\(isolation) --group dev",
		"\(run) python -B -m tools.ci.toolchain.native --root . --mise\(tools)",
		"\(run) \(nativeNpm) --seed ci --ignore-scripts\(npm)",
		"\(run) python -B -I tools/ci/toolchain/fixture_supply.py .",
		"\(run) \(bindTrust)",
	]
}
let githubBootstrap = (bootstrapCommands & {offline: "", isolation: "", run: "uv run --frozen", tools: " vale", npm: ""}).out
let githubBootstrapNames = [
	"Synchronize build-only Python dependencies",
	"Synchronize locked Python environment",
	"Prepare locked native tool supply",
	"Install locked npm packages",
	"Provision test fixture supply",
	"Bind operator commit trust",
]

// The immutable image is the offline supply; its manifest is checked against this checkout first.
let gitlabBootstrap = list.Concat([["sha256sum --check --quiet \"$ETHOS_CI_SUPPLY_MANIFEST\""], (bootstrapCommands & {
	offline:   " --offline"
	isolation: " --no-build-isolation"
	run:       offlineRun
	tools:     " vale gitleaks scc syft"
	npm:       " --offline"
}).out])
let githubPythonBootstrap = list.Concat([[{
	uses: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
	with: {
		"fetch-depth":         0
		ref:                   githubSourceSHA
		"persist-credentials": false
	}
}, {
	uses: "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"
	with: {
		version:          _inputs.mise.tools.uv
		"python-version": "3.14"
	}
}, {
	name: "Provision native Python image supply"
	run:  "uv python install --no-bin 3.14"
}], [for index, command in githubBootstrap {
	name: githubBootstrapNames[index]
	run:  command
}]])

let releaseTagRef = "refs/tags/${{ inputs.release_tag }}"

// A release run is an explicit dispatch from accepted main naming one signed tag and its commit.
let regularRun = "!inputs.supply_image && !inputs.release_tag && !inputs.journey_tag && !inputs.scan_tag"
let releaseRun = "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && inputs.release_tag != ''"
let releaseArguments = "--release --expect-head ${{ inputs.release_head }}"

// A journey run qualifies one already published release again, with the dispatching ref's code.
let journeyRun = "github.event_name == 'workflow_dispatch' && inputs.journey_tag != ''"

// A scan run reports one already published release's advisories again from its inventories.
let scanRun = "github.event_name == 'workflow_dispatch' && inputs.scan_tag != ''"

// A batch-head dispatch names the commit it qualifies on every platform before the release lane
// tags it. A run at any other commit qualifies nothing: its commit-scoped jobs are skipped and
// the aggregate fails.
let qualifyRun = "github.event_name == 'workflow_dispatch' && inputs.qualify_head != ''"

// A rehearsal dispatch names the commit whose release it rehearses before the tag. It
// qualifies that commit as a batch-head dispatch does, and it also builds every release
// platform with release identity, assembles the assets without publishing them and runs the
// adopter journey on them. No script holds the dispatch's value: a rehearsal job runs only at
// the named commit, so its steps name the runner's own commit.
let rehearsalRun = "github.event_name == 'workflow_dispatch' && inputs.rehearse_head != ''"
let headMatches = "(inputs.qualify_head == '' || inputs.qualify_head == github.sha) && (inputs.rehearse_head == '' || inputs.rehearse_head == github.sha)"

// A dispatch that also names a release, a journey, a scan or the supply image rehearses nothing,
// so a rehearsal job never uploads an artifact name that a release job of the same run uploads.
let rehearsalLeg = "\(regularRun) && \(rehearsalRun) && inputs.rehearse_head == github.sha"
let rehearsalArguments = "--release --rehearse --expect-head ${{ github.sha }}"

// The drift schedule runs every leg on the default branch. Saturday 19:00 UTC is provisional
// until the owner confirms it.
let driftSchedule = "0 19 * * 6"
let fullRun = "(\(qualifyRun)) || (\(rehearsalRun)) || github.event_name == 'schedule'"

// A main push moves main to the accepted commit that dev's run of the same commit verifies, so it
// repeats none of the commit-scoped jobs and only admits its pushed range (decision D11).
let mainPush = "github.event_name == 'push' && github.ref == 'refs/heads/main'"
let commitRun = "\(regularRun) && !(\(mainPush)) && (\(headMatches))"
let pushedRange = "\(sourceCLI) hook commit-range --target-ref \"${TARGET_REF}\" --proposed-head \"${PROPOSED_HEAD}\" --remote-head \"${REMOTE_HEAD}\" --remote origin --root . --json"
let fetchedRange = "git cat-file -e \"${REMOTE_HEAD}^{commit}\" 2>/dev/null || git fetch --no-tags origin \"${REMOTE_HEAD}\" || true"
let pullRequestRange = "\(sourceCLI) hook commit-range --target-ref \"${TARGET_REF}\" --proposed-head \"${PROPOSED_HEAD}\" --remote-head \"${REMOTE_HEAD}\" --remote origin --root . --json"

// The per-push jobs and the condition each runs under. Every push and pull request admits its own
// range once, in commit-policy. The aggregate requires success of a required job whose condition
// holds and expects any other to be skipped, so a job that wrongly skips fails it. The external
// link job observes sites that the repository does not own: it reports and is allowed to fail on
// both providers, so the aggregate neither needs it nor reads its result. A suite leg runs only
// in a full run, so a push or pull request expects it skipped.
let admissionRun = "github.event_name == 'push' || github.event_name == 'pull_request'"
let requiredJobs = {
	"commit-policy":    admissionRun
	"host-conformance": commitRun
	quality:            commitRun
	for leg in suiteLegs {
		(leg.job): suiteRun
	}
}
let perPushJobs = {
	requiredJobs
	"external-links": commitRun
}
let expectedResults = strings.Join([for job, condition in requiredJobs {"needs.\(job).result == ((\(condition)) && 'success' || 'skipped')"}], " && ")

// A newer push of a proposal ref, or to a pull request, replaces the head that its earlier run
// verifies, so that run is cancelled. Every other run has a group of its own and never waits for
// or cancels another.
let proposalPush = "github.event_name == 'push' && startsWith(github.ref, 'refs/heads/proposal/')"
let concurrencyGroup = "(\(proposalPush) || github.event_name == 'pull_request') && format('{0}-{1}', github.workflow, github.ref) || format('{0}-run-{1}', github.workflow, github.run_id)"

// Minutes per job class, the one table of hosted timeouts. Each exceeds the longest timeout of
// the gates its class runs, which compiled.checks enforces. Read on 2026-11-14 from both Forges'
// job history, GitHub from 2026-10-25 and GitLab from 2026-09-19. A value is the p99 of its
// class's slowest leg over successful jobs, times 1.25, rounded up to 5 minutes; it is never below
// the longest successful job of the class nor at or below the class's longest gate timeout.
//   admission   n=512   p99 11.7, longest 24.4, both GitLab
//   conformance n=1917  p99 20.4, macOS arm64; 35 is the step above local-install-smoke
//   fullSet     n=449   p99 38.7 on GitHub; GitLab's 60-minute limit stopped 5 jobs, so its p99
//                       is unknown; 130 is above unit-architecture's 120 minutes
//   observation n=926   p99 5.4, longest 21.1, both GitLab npm
//   aggregate   n=448   p99 0.2, the two jobs it replaces
// Supply (n=26, longest 4.1), release (n=163, at most 27 on a leg, longest 86.0) and publication
// (n=33, longest 2.2) have under 100 samples on a leg and stay provisional. The suite class
// takes the full set's minutes, which are the 120 of the gate whose suite it repeats and the
// leg's setup margin, and stays provisional too. Its first samples are of run 43991840423 on
// 2026-11-17: Python 3.12 38.0 and Python 3.13 35.9, beside 38.7 for the quality gates job of
// that run; those legs have since left the matrix, and the one Linux x64 leg at Python 3.14 has
// no sample yet. Over the dispatched runs of 2026-11-16
// and 2026-11-17 the two Linux legs passed 12 times, longest 60.8.
let timeoutMinutes = {
	admission:   25
	conformance: 35
	fullSet:     130
	suite:       130
	observation: 25
	aggregate:   5
	supply:      90
	release:     120
	publication: 45
}

// Days a hosted artifact is kept, on every upload step and every GitLab archive. A job reads
// artifacts of its own run alone, as release publication does; the days serve a later reader.
let artifactRetentionDays = 14

// The gates whose commands a job class runs; the full set is the registry's own.
let conformanceGates = ["build", "local-install-smoke", "javascript-tests", "release-sbom"]
let classGates = {
	admission:   ["commit-ranges"]
	conformance: conformanceGates
	release:     conformanceGates
	fullSet:     _inputs.gate_registry.proof_sets.full
	suite:       [suiteGate]
	observation: ["external-links", "javascript-tests"]
}

// Host conformance runs one leg per operating system and architecture at the one supported Python
// version. A leg is named by its platform id and Python version; the runner label that provides
// the platform may change without renaming the job. A push, a pull request, a batch-head dispatch
// and the drift schedule all run these same legs, so there is no fuller tier to add.
let conformanceLegs = [
	{platform: "linux-x64", runner: "ubuntu-latest", python: "3.14", timeout: timeoutMinutes.conformance},
	{platform: "macos-arm64", runner: "macos-latest", python: "3.14", timeout: timeoutMinutes.conformance},
]
let conformanceMatrix = "${{ fromJSON('\(json.Marshal(conformanceLegs))') }}"

// The suite runs once per release on both operating systems and both architectures at the one
// supported Python version. The quality job runs it on Linux arm64 and the local proof on macOS
// arm64, both at the locked Python; a batch-head dispatch or the drift schedule adds the Linux x64
// leg. A leg repeats the suite of the test gate through the shipped probe, on its own interpreter
// and within that gate's deadline, and records coverage without deciding the floor. Every leg
// blocks the aggregate.
let suiteGate = "unit-architecture"
let suiteDeadline = [for gate in _inputs.gate_registry.gates if gate.id == suiteGate {gate.timeout_seconds}][0]

// What a leg spends outside its suite: the supply steps before the probe and the upload after
// it. In the hosted runs of 2026-11-16 the same supply steps took 36 seconds on Linux arm64
// (n=1); ten minutes is sixteen times that. A suite job outlives the deadline by this margin, so
// the leg's own deadline reports before its job's.
let suiteSetupSeconds = 600
let suiteRun = "(\(commitRun)) && (\(fullRun))"
let suiteLegs = [{
	platform: "linux-x64"
	runner:   "ubuntu-latest"
	python:   "3.14"
	job:      "suite-linux-x64-py314"
}]

// Each release leg qualifies the one host platform it declares, on the runner that provides it.
// Every platform must publish.
let releaseLegs = [
	{host: "linux-x64", os: "ubuntu-latest", python: "3.14"},
	{host: "linux-arm64", os: "ubuntu-24.04-arm", python: "3.14"},
	{host: "macos-arm64", os: "macos-latest", python: "3.14"},
]
let releaseLegRun = "${{ contains(fromJSON('\(json.Marshal([for leg in releaseLegs {"\(leg.host) \(leg.python)"}]))'), format('{0} {1}', matrix.platform, matrix.python)) }}"
let releaseHosts = "--hosts \(strings.Join([for leg in releaseLegs {leg.host}], ","))"

// The adopter journey runs from the published artifacts on every host that the release publishes.
let journeyLegs = releaseLegs

// The host-conformance supply order that both hosted systems prove: checkout, Python image,
// build-only dependencies, native and npm supply, then the project environment.
let githubHostSupplyAt = {
	checkout: string
	python:   string
	out: [{
		uses: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
		with: {
			"fetch-depth":         0
			ref:                   checkout
			"persist-credentials": false
		}
	}, {
		uses: "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"
		with: {
			version:          _inputs.mise.tools.uv
			"python-version": python
		}
	}, {
		name: "Provision native Python image supply"
		run:  "uv python install --no-bin \(python)"
	}, {
		name: "Synchronize build-only Python dependencies"
		run:  "uv sync --locked --no-install-project --group dev"
	}, {
		name: "Prepare locked native build supply"
		env: PYTHONPATH: "src"
		run: "uv run --no-sync python -B tools/ci/toolchain/native.py --root . --mise vale"
	}, {
		name: "Install locked npm packages"
		env: PYTHONPATH: "src"
		run: "uv run --no-sync \(nativeNpm) --seed ci --ignore-scripts"
	}, {
		name: "Synchronize locked Python environment"
		run:  "uv sync --locked --group dev"
	}]
}

// One declaration of a release leg's job. A release run checks out the signed tag that admits
// its bytes; a rehearsal checks out the rehearsed head, which its own signature admits.
let releaseLegJob = {
	label:     string
	condition: string
	source:    string
	arguments: string
	admission: string
	out: {
		name:              "\(label) runtime ${{ matrix.host }}"
		"runs-on":         "${{ matrix.os }}"
		"timeout-minutes": timeoutMinutes.release
		if:                "${{ \(condition) }}"
		env: {
			ETHOS_COMMIT_ALLOWED_SIGNERS: "${{ vars.ETHOS_COMMIT_ALLOWED_SIGNERS }}"
			UV_PYTHON_INSTALL_DIR:        "${{ github.workspace }}/build/runtime/python"
		}
		strategy: {
			"fail-fast": false
			matrix: {
				host:    [for leg in releaseLegs {leg.host}]
				include: releaseLegs
			}
		}
		steps: list.Concat([(githubHostSupplyAt & {checkout: source, python: "${{ matrix.python }}"}).out, [{
			name: "Bind operator commit trust"
			run:  "uv run --frozen \(bindTrust)"
		}, {
			name: "Build the release wheel \(admission) admits"
			run:  "uv run --frozen python -m nox -s build -- \(arguments)"
		}, {
			name: "Qualify the release wheel and retain its runtime archive"
			run:  "uv run --frozen python -m nox -s install_smoke -- \(arguments)"
		}, {
			// Syft reads the kept archive here, in a job without write permission.
			name: "Declare the components of the retained runtime archive"
			run:  "uv run --frozen python -m nox -s supply_chain -- --host ${{ matrix.host }}"
		}, {
			uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
			with: {
				name: "release-runtime-${{ matrix.host }}"
				path: """
					build/artifacts/release/python/
					build/artifacts/native/
					build/evidence/local-install/release-smoke.json
					build/evidence/release/runtime.spdx.json
					build/evidence/release/runtime.syft.json

					"""
				"if-no-files-found": "error"
				"retention-days":    artifactRetentionDays
			}
		}]])
	}
}

compiled: {
	checks: {
		uniqueGates:        true & list.UniqueItems(_gateIDs)
		uniqueReleaseHosts: true & list.UniqueItems([for leg in releaseLegs {leg.host}])
		uniqueFull:         true & list.UniqueItems(_inputs.gate_registry.proof_sets.full)
		for id in _inputs.gate_registry.proof_sets.full {
			"full:\(id)": true & list.Contains(_gateIDs, id)
		}
		for gate in _inputs.gate_registry.gates {
			for dependency in gate.depends_on {
				"dependency:\(gate.id):\(dependency)": true & list.Contains(_gateIDs, dependency)
			}
		}

		// A job outlives every gate it runs, so a gate's own deadline reports before the job's.
		for class, ids in classGates {
			for id in ids {
				"timeout-gate:\(class):\(id)": true & list.Contains(_gateIDs, id)
			}
			for gate in _inputs.gate_registry.gates if list.Contains(ids, gate.id) {
				"timeout:\(class):\(gate.id)": true & (timeoutMinutes[class]*60 > gate.timeout_seconds)
			}
		}
		"timeout-setup:suite": true & (timeoutMinutes.suite*60 >= suiteDeadline+suiteSetupSeconds)
	}
	providers: {github: githubView, gitlab: gitlabView}
}

github: {
	name: "ETHOS CI"
	on: {
		pull_request: null
		push: branches: [
			"dev",
			"main",
			"proposal/**",
		]
		schedule: [{cron: driftSchedule}]
		workflow_dispatch: inputs: {
			supply_image: {
				description: "Build the locked Linux ARM64 CI supply image"
				required:    false
				type:        "boolean"
				default:     false
			}
			release_tag: {
				description: "Qualify and publish this signed release tag"
				required:    false
				type:        "string"
				default:     ""
			}
			release_head: {
				description: "The exact commit that the release tag signs"
				required:    false
				type:        "string"
				default:     ""
			}
			journey_tag: {
				description: "Qualify this published release on the adopter journey alone"
				required:    false
				type:        "string"
				default:     ""
			}
			journey_previous: {
				description: "Comma-separated earlier published release tags that the journey upgrades from; empty selects the latest earlier published release"
				required:    false
				type:        "string"
				default:     ""
			}
			scan_tag: {
				description: "Report the binary advisories of this published release's inventories alone"
				required:    false
				type:        "string"
				default:     ""
			}
			qualify_head: {
				description: "Qualify this exact commit, the head of the dispatching ref, on every platform"
				required:    false
				type:        "string"
				default:     ""
			}
			rehearse_head: {
				description: "Rehearse the release of this exact commit, the head of the dispatching ref, before its tag"
				required:    false
				type:        "string"
				default:     ""
			}
		}
	}
	permissions: contents: "read"
	concurrency: {
		group:                "${{ \(concurrencyGroup) }}"
		"cancel-in-progress": true
	}
	env: #ExecutionEnvironment & {
		UV_CACHE_DIR:            "${{ github.workspace }}/build/runtime/tool-cache/uv"
		ETHOS_CI_TOOL_CACHE_DIR: "${{ github.workspace }}/build/runtime/tool-cache/ci-tools"
	}
	jobs: {
		"supply-image": {
			name: "locked Linux ARM64 supply"
			// A lane that changes a hashed supply input builds its image from its proposal ref, so the
			// binding lands with that input and GitLab never verifies a head without its supply.
			if:                "${{ github.event_name == 'workflow_dispatch' && (github.ref == 'refs/heads/dev' || startsWith(github.ref, 'refs/heads/proposal/')) && inputs.supply_image }}"
			"runs-on":         "ubuntu-24.04-arm"
			"timeout-minutes": timeoutMinutes.supply
			permissions: {
				contents: "read"
				packages: "write"
			}
			steps: [{
				uses: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
				with: {
					"fetch-depth":         0
					ref:                   githubSourceSHA
					"persist-credentials": false
				}
			}, {
				// A build check reads every stage, so the smoke stage's named context must resolve.
				name: "Check the supply definition"
				run:  "docker buildx build --check --platform linux/arm64 --file \(supplyDockerfile) --build-context workspace=. ."
			}, {
				// The smoke stage runs this checkout offline as the image's unprivileged user.
				name: "Accept the supply offline against this checkout"
				run:  "docker buildx build --platform linux/arm64 --file \(supplyDockerfile) --target smoke --build-context workspace=. ."
			}, {
				name: "Build the supply image"
				run:  "docker buildx build --platform linux/arm64 --file \(supplyDockerfile) --target supply --tag \(supplyImage) --load ."
			}, {
				uses: "docker/login-action@8aa5831fb8d48d8f76594c7ddde61ae58019f550"
				with: {
					registry: "ghcr.io"
					username: "${{ github.actor }}"
					password: "${{ secrets.GITHUB_TOKEN }}"
				}
			}, {
				name: "Publish the supply image"
				run:  "docker push \(supplyImage)"
			}, {
				name: "Inspect the published supply image"
				run:  "docker buildx imagetools inspect \(supplyImage)"
			}]
		}
		"commit-policy": {
			name:              "commit policy"
			"runs-on":         "ubuntu-24.04-arm"
			if:                "${{ \(perPushJobs["commit-policy"]) }}"
			"timeout-minutes": timeoutMinutes.admission
			env: ETHOS_COMMIT_ALLOWED_SIGNERS: "${{ vars.ETHOS_COMMIT_ALLOWED_SIGNERS }}"
			steps: list.Concat([githubPythonBootstrap, [{
				name: "Fetch the pushed range remote head"
				if:   "github.event_name == 'push' && github.event.before != '0000000000000000000000000000000000000000'"
				env: REMOTE_HEAD: "${{ github.event.before }}"
				run: fetchedRange
			}, {
				name: "Admit pushed commit range"
				if:   "github.event_name == 'push'"
				env: {
					TARGET_REF:    "${{ github.ref }}"
					PROPOSED_HEAD: "${{ github.sha }}"
					REMOTE_HEAD:   "${{ github.event.before }}"
				}
				run: pushedRange
			}, {
				name: "Admit pull request commit range"
				if:   "github.event_name == 'pull_request'"
				env: {
					TARGET_REF:    "refs/heads/${{ github.event.pull_request.base.ref }}"
					PROPOSED_HEAD: "${{ github.event.pull_request.head.sha }}"
					REMOTE_HEAD:   "${{ github.event.pull_request.base.sha }}"
				}
				run: pullRequestRange
			}]])
		}
		"host-conformance": {
			name:              "${{ matrix.platform }} / Python ${{ matrix.python }}"
			"runs-on":         "${{ matrix.runner }}"
			if:                "${{ \(perPushJobs["host-conformance"]) }}"
			"timeout-minutes": "${{ matrix.timeout }}"
			env: UV_PYTHON_INSTALL_DIR: "${{ github.workspace }}/build/runtime/python"
			strategy: {
				"fail-fast": false
				matrix: include: conformanceMatrix
			}
			steps: list.Concat([(githubHostSupplyAt & {checkout: githubSourceSHA, python: "${{ matrix.python }}"}).out, [{
				name: "Execute wheel conformance"
				run:  "uv run --frozen python -m nox -s host_conformance"
			}, {
				// A leg on a release leg's runner and Python catalogs the archive its smoke kept, as the
				// release leg will, so the release's inventory step never first runs at release time. Its
				// log carries the evidence, including any component declared from the locked supply.
				name: "Declare the components of the kept runtime archive"
				if:   releaseLegRun
				run:  "uv run --frozen python -m nox -s supply_chain"
			}, {
				name: "Execute native npm package tests"
				run:  "uv run --frozen python -m nox -s javascript_tests"
			}, {
				name: "Upload host conformance receipt"
				if:   "always()"
				uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
				with: {
					name: "host-conformance-${{ matrix.platform }}-py${{ matrix.python }}"
					path: """
						build/evidence/local-install/smoke.json
						build/evidence/local-install/smoke.events.jsonl
						"""
					"if-no-files-found": "error"
					"retention-days":    artifactRetentionDays
				}
			}]])
		}
		quality: {
			name:              "quality gates"
			"runs-on":         "ubuntu-24.04-arm"
			"timeout-minutes": timeoutMinutes.fullSet
			if:                "${{ \(perPushJobs.quality) }}"
			env: ETHOS_COMMIT_ALLOWED_SIGNERS: "${{ vars.ETHOS_COMMIT_ALLOWED_SIGNERS }}"
			steps: list.Concat([githubPythonBootstrap, [{
				// The registry owns gate order and package creation. Execute it once;
				// independently required hosted checks below project this exact result.
				name: "HEAD-bound hosted verification receipt"
				run:  "\(offlineRun) python -m nox -s hosted_verification"
			}, {
				name: "Upload proof receipt"
				if:   "always()"
				uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
				with: {
					name: "ethos-proof-receipt"
					path: """
						build/evidence/quality/proof/
						build/evidence/quality/tests/pytest/junit*.xml
						build/evidence/quality/tests/coverage/coverage.xml
						build/evidence/quality/tests/allure/

						"""
					"if-no-files-found": "error"
					"retention-days":    artifactRetentionDays
				}
			}, {
				uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
				with: {
					name:                "python-distributions"
					"if-no-files-found": "error"
					"retention-days":    artifactRetentionDays
					path: """
						build/artifacts/python/
						build/evidence/release/

						"""
				}
			}]])
		}
		"external-links": {
			name:                "external link health"
			"runs-on":           "ubuntu-latest"
			"timeout-minutes":   timeoutMinutes.observation
			if:                  "${{ \(perPushJobs["external-links"]) }}"
			"continue-on-error": true
			steps: list.Concat([githubPythonBootstrap, [{
				name: "External links"
				run:  "\(offlineRun) python -m nox -s external_links"
			}, {
				name: "Upload external link observation"
				if:   "always()"
				uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
				with: {
					name:                "ethos-external-link-health"
					path:                "build/evidence/quality/external-links/report.json"
					"if-no-files-found": "error"
					"retention-days":    artifactRetentionDays
				}
			}]])
		}
		// One job per suite leg, each needed by the aggregate.
		for leg in suiteLegs {
			(leg.job): {
				name:              "suite \(leg.platform) / Python \(leg.python)"
				"runs-on":         leg.runner
				"timeout-minutes": timeoutMinutes.suite
				if:                "${{ \(suiteRun) }}"
				env: {
					ETHOS_COMMIT_ALLOWED_SIGNERS: "${{ vars.ETHOS_COMMIT_ALLOWED_SIGNERS }}"
					UV_PYTHON_INSTALL_DIR:        "${{ github.workspace }}/build/runtime/python"
				}
				steps: list.Concat([(githubHostSupplyAt & {checkout: githubSourceSHA, python: leg.python}).out, [{
					// The suite reaches the native tools from the prepared supply, never from PATH.
					name: "Prepare the locked native tools of the suite"
					run:  "uv run --frozen python -B -m tools.ci.toolchain.native --root . --mise gitleaks scc syft vale"
				}], [for index, command in githubBootstrap if index > 3 {
					name: githubBootstrapNames[index]
					run:  command
				}], [{
					// The probe copies the leg's reports to this root, whether its tests pass or fail.
					name: "Repeat the suite on this leg and record its coverage"
					env: ETHOS_NATIVE_OUTPUT_DIR: "${{ github.workspace }}/build/evidence/quality/tests"
					run: "uv run --frozen python -m nox -s suite_leg -- \(suiteDeadline)"
				}, {
					name: "Upload the suite leg reports"
					if:   "always()"
					uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
					with: {
						name: leg.job
						path: """
							build/evidence/quality/tests/pytest/junit*.xml
							build/evidence/quality/tests/coverage/coverage.xml
							"""
						"if-no-files-found": "error"
						"retention-days":    artifactRetentionDays
					}
				}]])
			}
		}

		// One aggregate reports the per-push jobs under a stable name, so a forge requires one
		// check. Its result is a host observation: a runner holds no repository proof.
		"hosted-checks": {
			name:              "hosted checks"
			"runs-on":         "ubuntu-latest"
			needs:             [for job, _ in requiredJobs {job}]
			if:                "${{ always() && (github.event_name != 'workflow_dispatch' || (\(regularRun))) }}"
			"timeout-minutes": timeoutMinutes.aggregate
			steps: [{
				name: "Require the expected result of every per-push job"
				env: EXPECTED: "${{ \(expectedResults) }}"
				run: "test \"$EXPECTED\" = true"
			}, {
				name: "Require the head that the dispatch qualifies"
				env: QUALIFIED: "${{ \(headMatches) }}"
				run: "test \"$QUALIFIED\" = true"
			}]
		}
		// The signed tag admits each build: a runner holds no repository proof. The wheel carries
		// its platform's Node and Vale, so every platform builds and qualifies its own wheel and
		// retains it beside the archive its release smoke built.
		"release-platforms":   (releaseLegJob & {label: "release", condition: releaseRun, source: releaseTagRef, arguments: releaseArguments, admission: "its signed tag"}).out
		"rehearsal-platforms": (releaseLegJob & {label: "rehearsal", condition: rehearsalLeg, source: githubSourceSHA, arguments: rehearsalArguments, admission: "the rehearsed head"}).out
		"release-publish": {
			name:              "release publication"
			"runs-on":         "ubuntu-latest"
			"timeout-minutes": timeoutMinutes.publication
			needs:             "release-platforms"
			// The build legs must have passed before the approval is asked for (2026-12-14): the
			// condition holds a status function, so the implicit success() is dropped, and without
			// this the owner was asked to approve a publication whose assemblies fail.
			if: "${{ !cancelled() && \(releaseRun) && needs.release-platforms.result == 'success' }}"
			// The environment binds the owner's approval before the first step (2026-12-14): the
			// forge holds immutable releases and the `release` environment, whose only reviewer is
			// the owner and whose branch policy admits `main` alone. This job is the only release
			// job that writes, so it is the one gated.
			environment: "release"
			permissions: {
				contents:     "write"
				"id-token":   "write"
				attestations: "write"
			}
			steps: [{
				uses: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
				with: {
					ref:                   releaseTagRef
					"persist-credentials": false
				}
			}, {
				uses: "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"
				with: {
					version:          _inputs.mise.tools.uv
					"python-version": "3.14"
				}
			}, {
				uses: "actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333"
				with: path: "build/release/inputs"
			}, {
				// The assembler admits only archives whose qualification evidence matches their bytes.
				name: "Assemble the qualified release assets"
				run:  "uv run --no-project python -B -I tools/ci/delivery/release_assets.py --version-file VERSION --source build/release/inputs --output build/release/out --download-prefix https://github.com/${{ github.repository }}/releases/download --changelog CHANGELOG.md --expect-head ${{ inputs.release_head }} \(releaseHosts)"
			}, {
				// Mise's github backend verifies these attestations when it installs a pinned release;
				// they also bind each runtime archive's two inventories to the release workflow, and
				// the checksum file that the accepted release identity and a channel formula read.
				name: "Attest the release archives and wheels"
				uses: "actions/attest-build-provenance@4d101475d8b20a2381f78447822ac1eab6504dd8"
				with: "subject-path": "build/release/out/assets/ethos-*.tar.gz\nbuild/release/out/assets/ethos-*.whl\nbuild/release/out/assets/ethos-*.spdx.json\nbuild/release/out/assets/ethos-*.syft.json\nbuild/release/out/assets/SHA256SUMS"
			}, {
				name: "Publish the signed release"
				env: GH_TOKEN: "${{ github.token }}"
				run: "gh release create ${{ inputs.release_tag }} --repo ${{ github.repository }} --prerelease=${{ contains(inputs.release_tag, '-') }} --verify-tag --title \"ETHOS ${{ inputs.release_tag }}\" --notes-file build/release/out/notes.md build/release/out/assets/*"
			}]
		}
		// Grype reads only the inventories the release published; its report never blocks it.
		"release-binary-scan": {
			name:                "release binary scan"
			"runs-on":           "ubuntu-latest"
			"timeout-minutes":   timeoutMinutes.publication
			needs:               "release-publish"
			if:                  "${{ !cancelled() && ((\(releaseRun) && needs.release-publish.result == 'success') || (\(scanRun))) }}"
			"continue-on-error": true
			permissions: contents: "read"
			env: {
				GH_TOKEN:              "${{ github.token }}"
				UV_PYTHON_INSTALL_DIR: "${{ github.workspace }}/build/runtime/python"
			}
			steps: list.Concat([(githubHostSupplyAt & {checkout: githubSourceSHA, python: "3.14"}).out, [{
				name: "Scan the published runtime inventories"
				run:  "uv run --frozen python -m nox -s release_binary_scan -- --tag ${{ inputs.release_tag || inputs.scan_tag }}"
			}, {
				name: "Upload the release binary scan report"
				if:   "always()"
				uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
				with: {
					name:                "release-binary-scan"
					path:                "build/evidence/release-binary-scan/"
					"if-no-files-found": "error"
					"retention-days":    artifactRetentionDays
				}
			}]])
		}
		"release-journey": {
			name:              "release journey ${{ matrix.host }}"
			"runs-on":         "${{ matrix.os }}"
			"timeout-minutes": timeoutMinutes.release
			needs:             "release-publish"
			if:                "${{ !cancelled() && ((\(releaseRun) && needs.release-publish.result == 'success') || (\(journeyRun))) }}"
			permissions: {
				contents:     "read"
				attestations: "read"
			}
			env: {
				GH_TOKEN:              "${{ github.token }}"
				UV_PYTHON_INSTALL_DIR: "${{ github.workspace }}/build/runtime/python"
			}
			strategy: {
				"fail-fast": false
				matrix: {
					host:    [for leg in journeyLegs {leg.host}]
					include: journeyLegs
				}
			}
			steps: list.Concat([(githubHostSupplyAt & {checkout: githubSourceSHA, python: "${{ matrix.python }}"}).out, [{
				name: "Qualify the published release on the adopter journey"
				env: JOURNEY_PREVIOUS: "${{ inputs.journey_previous }}"
				run: "uv run --frozen python -m nox -s release_journey -- --tag ${{ inputs.release_tag || inputs.journey_tag }} --previous \"$JOURNEY_PREVIOUS\""
			}, {
				name: "Upload the release journey receipt"
				if:   "always()"
				uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
				with: {
					name:                "release-journey-${{ matrix.host }}"
					path:                "build/evidence/release-journey/"
					"if-no-files-found": "error"
					"retention-days":    artifactRetentionDays
				}
			}]])
		}
		// A rehearsal assembles what the release run would publish and stops there: this job holds
		// no write permission, attests nothing and creates no release.
		"rehearsal-assets": {
			name:              "rehearsal assembly"
			"runs-on":         "ubuntu-latest"
			"timeout-minutes": timeoutMinutes.publication
			needs:             "rehearsal-platforms"
			if:                "${{ !cancelled() && \(rehearsalLeg) }}"
			steps: [{
				uses: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
				with: {
					ref:                   githubSourceSHA
					"persist-credentials": false
				}
			}, {
				uses: "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"
				with: {
					version:          _inputs.mise.tools.uv
					"python-version": "3.14"
				}
			}, {
				uses: "actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333"
				with: {
					path:    "build/release/inputs"
					pattern: "release-runtime-*"
				}
			}, {
				// The version file is the product version's one carrier; the tag does not exist yet.
				name: "Assemble the rehearsed release assets"
				run:  "uv run --no-project python -B -I tools/ci/delivery/release_assets.py --version-file VERSION --source build/release/inputs --output build/release/out --download-prefix https://github.com/${{ github.repository }}/releases/download --changelog CHANGELOG.md --expect-head ${{ github.sha }} \(releaseHosts)"
			}, {
				uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
				// Only the small files travel: each journey leg takes its archive from its own
				// build leg's upload and admits it by the checksum file.
				with: {
					name:                "rehearsal-assets"
					path:                "build/release/out/assets/SHA256SUMS\nbuild/release/out/assets/ethos-*.mise.toml"
					"if-no-files-found": "error"
					"retention-days":    artifactRetentionDays
				}
			}]
		}
		// The journey of the release run, on the assembly of this run in place of a published
		// release: the predecessors still come from the forge, by their exact pins.
		"rehearsal-journey": {
			name:              "rehearsal journey ${{ matrix.host }}"
			"runs-on":         "${{ matrix.os }}"
			"timeout-minutes": timeoutMinutes.release
			needs:             "rehearsal-assets"
			if:                "${{ !cancelled() && \(rehearsalLeg) && needs.rehearsal-assets.result == 'success' }}"
			permissions: {
				contents:     "read"
				attestations: "read"
			}
			env: {
				GH_TOKEN:              "${{ github.token }}"
				UV_PYTHON_INSTALL_DIR: "${{ github.workspace }}/build/runtime/python"
			}
			strategy: {
				"fail-fast": false
				matrix: {
					host:    [for leg in journeyLegs {leg.host}]
					include: journeyLegs
				}
			}
			steps: list.Concat([(githubHostSupplyAt & {checkout: githubSourceSHA, python: "${{ matrix.python }}"}).out, [{
				uses: "actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333"
				with: {
					name: "release-runtime-${{ matrix.host }}"
					path: "build/release/rehearsal"
				}
			}, {
				uses: "actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333"
				with: {
					name: "rehearsal-assets"
					path: "build/release/rehearsal"
				}
			}, {
				name: "Qualify the rehearsed release on the adopter journey"
				run:  "uv run --frozen python -m nox -s release_journey -- --rehearse build/release/rehearsal"
			}, {
				name: "Upload the rehearsal journey receipt"
				if:   "always()"
				uses: "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
				with: {
					name:                "rehearsal-journey-${{ matrix.host }}"
					path:                "build/evidence/release-journey/"
					"if-no-files-found": "error"
					"retention-days":    artifactRetentionDays
				}
			}]])
		}
		// The rehearsal's one verdict and its receipt, written whether the legs passed or not, so a
		// failed rehearsal is as readable as a passed one. A runner holds no repository proof.
		"release-rehearsal": {
			name:              "release rehearsal"
			"runs-on":         "ubuntu-latest"
			needs:             ["hosted-checks", "rehearsal-platforms", "rehearsal-assets", "rehearsal-journey"]
			if:                "${{ always() && (\(rehearsalRun)) }}"
			"timeout-minutes": timeoutMinutes.aggregate
			// One expression over the needed jobs: a leg that skips by a wrong condition, or a
			// dispatch at another commit than the ref's, fails the verdict. The bound receipt
			// follows 0.2.0 (DR-0035, Waiver 4), so this job writes none.
			steps: [{
				name: "Require every rehearsal job and the hosted checks"
				env: REHEARSED: "${{ needs.hosted-checks.result == 'success' && needs.rehearsal-platforms.result == 'success' && needs.rehearsal-assets.result == 'success' && needs.rehearsal-journey.result == 'success' }}"
				run: "test \"$REHEARSED\" = true"
			}]
		}
	}
}

gitlab: {
	stages: [
		"quality",
		"verify",
	]

	// Candidate integration is local-only. Hosted pipelines run only for remote-eligible
	// branches, plus merge-request validation. A new commit of a proposal ref or of a merge
	// request cancels the jobs of the pipeline it supersedes; no new commit cancels a dev, main,
	// scheduled or batch-head pipeline. A batch-head pipeline declares the head it qualifies in
	// ETHOS_QUALIFY_HEAD; at any other commit it is not created, so it never passes without the
	// full set.
	workflow: {
		rules: [{
			if: "$CI_PIPELINE_SOURCE == \"merge_request_event\""
			auto_cancel: on_new_commit: "interruptible"
		}, {
			if:   "\(batchHead) && $ETHOS_QUALIFY_HEAD != $CI_COMMIT_SHA"
			when: "never"
		}, {
			if: batchHead
			auto_cancel: on_new_commit: "none"
		}, {
			if: "$CI_COMMIT_BRANCH == \"dev\" || $CI_COMMIT_BRANCH == \"main\""
			auto_cancel: on_new_commit: "none"
		}, {
			if: "$CI_COMMIT_BRANCH =~ /^proposal\\/.+$/"
			auto_cancel: on_new_commit: "interruptible"
		}, {
			when: "never"
		}]
	}
	variables: #ExecutionEnvironment & {
		// Full history keeps Git-derived ancestry and evidence checks available.
		GIT_DEPTH:                "0"
		UV_CACHE_DIR:             "/opt/ethos-supply/uv-cache"
		ETHOS_CI_TOOL_CACHE_DIR:  "/opt/ethos-supply/tool-cache"
		UV_PYTHON_INSTALL_DIR:    "/opt/ethos-supply/python"
		NPM_CONFIG_CACHE:         "/opt/ethos-supply/npm-cache"
		ETHOS_CI_SUPPLY_MANIFEST: "/opt/ethos-supply/input.sha256"
		// The commit the bound image was built from, so a job log names the image's source.
		ETHOS_CI_SUPPLY_SOURCE: gitlabImageSource
		// The runner gives the checkout to the image's unprivileged user instead of a zero umask.
		FF_DISABLE_UMASK_FOR_DOCKER_EXECUTOR: "true"
	}

	// Auto-retry every job on infrastructure failures only (image-pull timeouts to
	// Docker Hub, runner crashes, API hiccups) — the runner's egress to external
	// registries is intermittently flaky, and a governance gate that goes red on a
	// transient pull is noise, not a real breach. Never retries script_failure, so a
	// genuine gate breach still fails the pipeline.
	default: {
		tags: ["${ETHOS_GITLAB_RUNNER_TAG}"]
		// The workflow rule of each ref decides whether a new commit cancels anything.
		interruptible: true
		retry: {
			max: 2
			when: [
				"runner_system_failure",
				"stuck_pending_with_matching_runners",
				"stuck_pending_no_matching_runners",
				"no_updates_running",
				"no_updates_canceling",
				"api_failure",
				"scheduler_failure",
			]
		}
	}

	// The full registry owns quality, proof, package creation and SBOM once.
	// Commit admission and native host/Node conformance retain their own boundaries.
	"ethos:commit-policy": {
		image:         gitlabImage
		before_script: gitlabBootstrap
		stage:         "quality"
		timeout:       "\(timeoutMinutes.admission) minutes"
		variables: GIT_STRATEGY: "clone"
		rules: [{
			if: "$CI_PIPELINE_SOURCE == \"push\""
			variables: {
				ETHOS_COMMIT_TARGET_REF:    "refs/heads/${CI_COMMIT_BRANCH}"
				ETHOS_COMMIT_PROPOSED_HEAD: "${CI_COMMIT_SHA}"
				ETHOS_COMMIT_REMOTE_HEAD:   "${CI_COMMIT_BEFORE_SHA}"
			}
		}, {
			if: "$CI_PIPELINE_SOURCE == \"merge_request_event\" && $CI_MERGE_REQUEST_SOURCE_BRANCH_SHA && $CI_MERGE_REQUEST_TARGET_BRANCH_SHA"
			variables: {
				ETHOS_COMMIT_TARGET_REF:    "refs/heads/${CI_MERGE_REQUEST_TARGET_BRANCH_NAME}"
				ETHOS_COMMIT_PROPOSED_HEAD: "${CI_MERGE_REQUEST_SOURCE_BRANCH_SHA}"
				ETHOS_COMMIT_REMOTE_HEAD:   "${CI_MERGE_REQUEST_TARGET_BRANCH_SHA}"
			}
		}, {
			if: "$CI_PIPELINE_SOURCE == \"merge_request_event\" && $CI_MERGE_REQUEST_DIFF_BASE_SHA"
			variables: {
				ETHOS_COMMIT_TARGET_REF:    "refs/heads/${CI_MERGE_REQUEST_TARGET_BRANCH_NAME}"
				ETHOS_COMMIT_PROPOSED_HEAD: "${CI_COMMIT_SHA}"
				ETHOS_COMMIT_REMOTE_HEAD:   "${CI_MERGE_REQUEST_DIFF_BASE_SHA}"
			}
		}, {
			when: "never"
		}]
		script: ["git cat-file -e \"${ETHOS_COMMIT_REMOTE_HEAD}^{commit}\" 2>/dev/null || git fetch --no-tags origin \"${ETHOS_COMMIT_REMOTE_HEAD}\" || true", "\(sourceCLI) hook commit-range --target-ref \"${ETHOS_COMMIT_TARGET_REF}\" --proposed-head \"${ETHOS_COMMIT_PROPOSED_HEAD}\" --remote-head \"${ETHOS_COMMIT_REMOTE_HEAD}\" --remote origin --root . --json", "\(sourceCLI) hook commit-range --check peer-identity --target-ref \"${ETHOS_COMMIT_TARGET_REF}\" --proposed-head \"${ETHOS_COMMIT_PROPOSED_HEAD}\" --remote-head \"${ETHOS_COMMIT_REMOTE_HEAD}\" --remote origin --root . --json"]
	}
	"ethos:host-conformance": {
		image:         gitlabImage
		before_script: gitlabBootstrap
		stage:         "verify"
		timeout:       "\(timeoutMinutes.conformance) minutes"
		rules:         conformanceRules
		script:        ["\(offlineRun) python -m nox -s host_conformance"]
		artifacts: {
			when:      "always"
			expire_in: "\(artifactRetentionDays) days"
			paths: [
				"build/evidence/local-install/smoke.json",
				"build/evidence/local-install/smoke.events.jsonl",
			]
		}
	}
	"ethos:verify": {
		image:         gitlabImage
		before_script: gitlabBootstrap
		stage:         "verify"
		timeout:       "\(timeoutMinutes.fullSet) minutes"
		rules:         fullSetRules
		variables: {
			// GIT_DEPTH=0 does not repair a runner checkout that was previously
			// shallow. Reclone this history-sensitive execution owner so replay can
			// resolve pinned commits without repeating preparation for every gate.
			GIT_STRATEGY: "clone"
			// Scoped native process observation removes unrelated descriptor churn.
			// pytest-xdist's own `auto` bound: four workers through the full hosted
			// proof. The image's unprivileged user runs the entire job, preserving
			// process visibility and permission tests.
			PYTEST_XDIST_AUTO_NUM_WORKERS: "4"
		}
		script: [
			"\(offlineRun) python -m nox -s hosted_verification",
		]
		// GitHub retains raw Allure results and the Python distributions; GitLab's instance artifact
		// limit cannot hold them, so GitLab archives evidence.
		artifacts: {
			when:      "always"
			expire_in: "\(artifactRetentionDays) days"
			paths: [
				"build/evidence/quality/proof/",
				"build/evidence/quality/tests/pytest/junit*.xml",
				"build/evidence/quality/tests/coverage/coverage.xml",
				"build/evidence/quality/security/",
				"build/evidence/quality/secrets/",
				"build/evidence/release/",
			]
			reports: {
				junit: "build/evidence/quality/tests/pytest/junit*.xml"
				coverage_report: {
					coverage_format: "cobertura"
					path:            "build/evidence/quality/tests/coverage/coverage.xml"
				}
			}
		}
	}
	"ethos:external-links": {
		image:         gitlabImage
		stage:         "verify"
		timeout:       "\(timeoutMinutes.observation) minutes"
		rules:         fullSetRules
		allow_failure: true
		before_script: gitlabBootstrap
		script:        ["\(offlineRun) python -m nox -s external_links"]
		artifacts: {
			when:      "always"
			expire_in: "\(artifactRetentionDays) days"
			paths:     ["build/evidence/quality/external-links/report.json"]
		}
	}
	"ethos:npm": {
		stage:   "verify"
		timeout: "\(timeoutMinutes.observation) minutes"
		rules:   conformanceRules
		variables: NODE_VERSION: _inputs.mise.tools.node
		// The shared cache preparer owns Node; Nox owns package test execution.
		image:         gitlabImage
		before_script: gitlabBootstrap
		script: [
			"\(offlineRun) python -m nox -s javascript_tests",
		]
	}
	// One aggregate asserts the job set of the pipelines a merge is gated on, as GitHub's
	// `hosted checks` does. GitLab has no readable per-job result, so the assertion is presence:
	// this job's `needs` is not optional, and a needed job absent from the pipeline makes pipeline
	// creation fail. The set is the one that co-occurs on every push to a branch other than main
	// and on every merge request — commit policy by its push or merge-request rule, host
	// conformance and npm by the last `commitScopedRules` entry. `main` is excluded because its
	// set varies with the tree; external links because it is allowed to fail; the aggregate reads
	// no artifact of the jobs it needs, so it downloads none.
	"ethos:hosted-checks": {
		image:   gitlabImage
		stage:   "verify"
		timeout: "\(timeoutMinutes.aggregate) minutes"
		rules: [{
			if: "($CI_PIPELINE_SOURCE == \"push\" && $CI_COMMIT_BRANCH != \"main\") || $CI_PIPELINE_SOURCE == \"merge_request_event\""
		}]
		needs: [
			{job: "ethos:commit-policy", artifacts: false},
			{job: "ethos:host-conformance", artifacts: false},
			{job: "ethos:npm", artifacts: false},
		]
		script: ["echo \"hosted checks: ethos:commit-policy, ethos:host-conformance, ethos:npm are present in this pipeline\""]
	}
}

#ExecutionEnvironment: {
	...
	PYTHONWARNINGS:          "error"
	UV_LINK_MODE:            "copy"
	UV_CACHE_DIR:            string
	ETHOS_CI_TOOL_CACHE_DIR: string
}
