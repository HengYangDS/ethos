"""An isolated build environment provides every third-party module that a build hook imports."""

import ast
import importlib.metadata
import json
import subprocess
import sys
import tomllib
from pathlib import Path
from pathlib import PurePosixPath

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[2]
_DECLARATION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
_HOOK_IMPORT = "_source_module"
# The child hides every installed distribution outside the declared closure, as an isolated build
# environment does, so an optional import that a library guards stays optional.
_CHILD = """
import importlib, importlib.abc, importlib.machinery, importlib.metadata, json, re, sys
source, provided, module, function, *hooked = sys.argv[1:]
provided = set(json.loads(provided))
owners = importlib.metadata.packages_distributions()


class Isolation(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if path is not None or importlib.machinery.PathFinder.find_spec(name, [source]):
            return None
        top = owners.get(name)
        if not top or provided & {re.sub(r"[-_.]+", "-", owner).lower() for owner in top}:
            return None
        raise ModuleNotFoundError(f"undeclared build requirement: {name} ({', '.join(top)})")


sys.meta_path.insert(0, Isolation())
sys.path.insert(0, source)
getattr(importlib.import_module(module), function)()
for name in hooked:
    importlib.import_module(name)
"""


def test_an_isolated_build_environment_provides_every_module_the_hooks_import() -> None:
    """Run both hooks' imports with only the declared closure importable."""
    search, module, function = _version_hook()
    child = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            _CHILD,
            (ROOT / search).as_posix(),
            json.dumps(sorted(_provided())),
            module,
            function,
            *sorted(_hook_modules()),
        ],
        capture_output=True,
        check=False,
        text=True,
        timeout=120,
    )
    assert child.returncode == 0, child.stderr.strip().splitlines()[-1:]


def _version_hook() -> tuple[str, str, str]:
    """Return the version hook's search path, module and the function its expression calls."""
    version = _DECLARATION["tool"]["hatch"]["version"]
    (search,) = version["search-paths"]
    module = ".".join(PurePosixPath(version["path"]).relative_to(search).with_suffix("").parts)
    call = ast.parse(version["expression"], mode="eval").body
    assert isinstance(call, ast.Call), version["expression"]
    assert isinstance(call.func, ast.Name), version["expression"]
    assert not call.args, version["expression"]
    return search, module, call.func.id


def _hook_modules() -> set[str]:
    """Return every module that a declared custom build hook imports through its scoped helper."""
    targets = _DECLARATION["tool"]["hatch"]["build"]["targets"].values()
    paths = {target["hooks"]["custom"]["path"] for target in targets if "hooks" in target}
    names = {
        argument.value
        for path in paths
        for node in ast.walk(ast.parse((ROOT / path).read_text(encoding="utf-8")))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == _HOOK_IMPORT
        for argument in node.args
        if isinstance(argument, ast.Constant) and isinstance(argument.value, str)
    }
    assert names, f"no {_HOOK_IMPORT} call found in {sorted(paths)}"
    return names


def _provided() -> set[str]:
    """Return the distributions that the declared build requirements install, closure included."""
    pending = [Requirement(raw).name for raw in _DECLARATION["build-system"]["requires"]]
    provided: set[str] = set()
    while pending:
        name = canonicalize_name(pending.pop())
        if name in provided:
            continue
        provided.add(name)
        requires = map(Requirement, importlib.metadata.distribution(name).requires or ())
        pending.extend(
            requirement.name
            for requirement in requires
            if requirement.marker is None or requirement.marker.evaluate({"extra": ""})
        )
    return provided
