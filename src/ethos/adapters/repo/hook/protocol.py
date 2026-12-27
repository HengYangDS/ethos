"""Native Git hook protocol with demand-driven admission and no CLI dependency."""

import contextlib
import json
import os
import sqlite3
import subprocess
import sys
from functools import partial
from importlib import import_module
from pathlib import Path
from typing import IO

from ethos.adapters.host import require_supported_host
from ethos.adapters.repo.git import ref_head
from ethos.adapters.repo.git import repository_root
from ethos.adapters.repo.hook.binding import HOOK_NAMES
from ethos.contracts.outcome import error_verdict
from ethos.contracts.outcome import refused_gaps
from ethos.contracts.verdict import report_verdict

_ZERO_OIDS = {"0" * 40, "0" * 64}


def _failure_report(hook: str, error: BaseException) -> dict[str, object]:
    """Block one hook on its failure, keeping every gap and the verdict the error gives itself.

    The store and a failed command keep a code: their own messages carry paths and driver text,
    and a committer reads the code, not the prose. A refusal keeps all its gaps, and one whose
    write is unconfirmed stays `unknown` rather than reading as a known block.
    """
    if isinstance(error, sqlite3.Error):
        return blocked_report(hook, "hook_store_unavailable")
    if isinstance(error, subprocess.SubprocessError):
        return blocked_report(hook, "hook_process_failed")
    gaps = refused_gaps(error)
    verdict = error_verdict(error)
    return {
        **blocked_report(hook, gaps[0]),
        "verdict": verdict,
        # The hook does refuse either way, as Git Admission's own unknown report says; `state`
        # is what is known, so an unconfirmed Lease write never reads as a known block.
        "state": "unknown" if verdict == "unknown" else "blocked",
        "required_gaps": list(gaps),
    }


def execute_hook(root: Path, name: str, args: tuple[str, ...], *, stdin: IO[str]) -> int:
    """Parse one native invocation and load authority only for required admission."""
    repo = root.resolve()
    try:
        with import_module("ethos.repository.paradigm.parameters").repository_parameters(repo):
            if name not in HOOK_NAMES:
                reports = (blocked_report(name, "hook_name_invalid"),)
            elif name == "reference-transaction":
                reports = _reference_transaction(repo, args, stdin)
            else:
                admission = import_module("ethos.adapters.repo.hook.admission")
                # One push of many refs is one invocation: the Attestation set and the peer
                # advertisement are observed once for all the push updates.
                scope = (
                    import_module("ethos.adapters.repo.invocation_facts").invocation_scope()
                    if name == "pre-push"
                    else contextlib.nullcontext()
                )
                with scope:
                    reports = admission.admit_hook(repo, name, args, stdin=stdin)
    except (
        OSError,
        RuntimeError,
        TypeError,
        ValueError,
        ImportError,
        sqlite3.Error,
        subprocess.SubprocessError,
    ) as error:
        reports = (_failure_report(name, error),)
    failed = next((report for report in reports if report_verdict(report) != "pass"), None)
    if failed is not None:
        try:
            output = json.dumps(
                failed,
                sort_keys=True,
                allow_nan=False,
                default=lambda value: import_module("ethos.contracts.value").mutable_json(value),
            )
        except TypeError, ValueError, RecursionError:
            output = json.dumps(blocked_report(name, "hook_report_not_json_native"), sort_keys=True)
        sys.stderr.write(output + "\n")
        return 1
    # A rule that reports before it refuses says so to the committer and admits.
    reported = [
        str(gap)
        for report in reports
        if isinstance(gaps := report.get("reported_gaps"), list)
        for gap in gaps
    ]
    if reported:
        note = json.dumps(
            {"hook": name, "verdict": "pass", "reported_gaps": reported}, sort_keys=True
        )
        # The verdict is decided: a note that cannot be written refuses nothing. It goes to
        # standard error's descriptor unbuffered, so that no failed write is tried again when
        # the process ends and turns its status; a process without that stream writes none.
        with contextlib.suppress(OSError, ValueError, AttributeError):
            os.write(sys.stderr.fileno(), f"{note}\n".encode())
    return 0


def _reference_transaction(
    root: Path, args: tuple[str, ...], stdin: IO[str]
) -> tuple[dict[str, object], ...]:
    """Admit a prepared transaction; Git's other states are not governed."""
    if (args[0] if args else "") != "prepared":
        return (passed_report("reference-transaction", "phase_not_governed"),)
    # A rebuild moves every ref at once, and its verification is one fact of the transaction.
    with import_module("ethos.adapters.repo.invocation_facts").invocation_scope():
        return _prepared_updates(root, stdin)


def _prepared_updates(root: Path, stdin: IO[str]) -> tuple[dict[str, object], ...]:
    reports = []
    admit = None
    for line in stdin:
        fields = line.split()
        if len(fields) != 3:
            reports.append(blocked_report("reference-transaction", "ref_update_invalid"))
            continue
        old_value, new_value, ref_name = fields
        if not ref_name.startswith(("refs/heads/", "refs/tags/")) or (
            old_value == new_value and old_value not in _ZERO_OIDS
        ):
            continue
        if old_value in _ZERO_OIDS and new_value in _ZERO_OIDS:
            # Git reports a deletion without its old value, and the packed-refs twin of any
            # deletion, as zero to zero; the prepared ref still holds the value it deletes.
            old_value = ref_head(root, ref_name, old_value)
        if admit is None:
            admission = import_module("ethos.adapters.repo.hook.admission")
            admit = partial(
                admission.admit_reference,
                selected_runtime=admission.current_runtime(Path(admission.git_common_dir(root))),
            )
        reports.append(admit(root, ref_name, old_value, new_value))
    return tuple(reports) or (passed_report("reference-transaction", "no_governed_updates"),)


def passed_report(hook: str, state: str) -> dict[str, object]:
    """Return the native hook success envelope, not mutation authority."""
    return {"verdict": "pass", "state": state, "hook": hook, "required_gaps": []}


def blocked_report(hook: str, gap: str, *, branch: str = "") -> dict[str, object]:
    """Retain the rejected native hook boundary and exact required gap."""
    return {
        "verdict": "block",
        "state": "blocked",
        "hook": hook,
        "branch": branch,
        "decision": {"action": "block", "reason": gap},
        "required_gaps": [gap],
    }


def main() -> None:
    """Consume Git's positional hook protocol from the package-selected launcher."""
    name, *arguments = sys.argv[1:] or [""]
    try:
        require_supported_host()
        root = repository_root(Path.cwd()) if name in HOOK_NAMES else Path.cwd()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.stderr.write(json.dumps(blocked_report(name, str(error)), sort_keys=True) + "\n")
        raise SystemExit(1) from error
    raise SystemExit(execute_hook(root, name, tuple(arguments), stdin=sys.stdin))


if __name__ == "__main__":
    main()
