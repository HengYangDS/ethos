"""An isolated build environment provides every third-party module that a build hook imports."""

import ast
import importlib.metadata
import json
import subprocess
import sys
import tomllib
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[2]
_DECLARATION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
_HOOK_IMPORT = "_source_module"
# The child runs both hooks through Hatchling's own loaders and hides every installed distribution
# outside the declared closure, as an isolated build environment does, so an optional import that a
# library guards stays optional. A distribution that a module of the product's source imports at
# module scope must itself be declared, so that the build resolves it at the product's own floor.
_CHILD = """
import ast, importlib.abc, importlib.machinery, importlib.metadata, json, os, re, sys
from pathlib import Path

root, declared, provided, version, hooks = sys.argv[1:]
declared, provided, hooks = set(json.loads(declared)), set(json.loads(provided)), json.loads(hooks)
source = str(Path(root, "src"))
owners = importlib.metadata.packages_distributions()


def foreign(name):
    top = name.partition(".")[0]
    if importlib.machinery.PathFinder.find_spec(top, [source]):
        return set()
    return {re.sub(r"[-_.]+", "-", owner).lower() for owner in owners.get(top, ())}


class Isolation(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        found = set() if path is not None else foreign(name)
        if not found or found & provided:
            return None
        named = ", ".join(sorted(found))
        raise ModuleNotFoundError(f"undeclared build requirement: {name} ({named})")


sys.meta_path.insert(0, Isolation())
from hatchling.builders.hooks.plugin.interface import BuildHookInterface
from hatchling.plugin.utils import load_plugin_from_script
from hatchling.version.source.code import CodeSource

CodeSource(root, json.loads(version)).get_version_data()
sys.path.insert(0, source)
for path, names in hooks.items():
    load_plugin_from_script(str(Path(root, path)), path, BuildHookInterface, "build_hook")
    for name in names:
        importlib.import_module(name)
undeclared = set()
for module in list(sys.modules.values()):
    file = getattr(module, "__file__", None) or ""
    if not file.startswith(source + os.sep):
        continue
    for node in ast.parse(Path(file).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Import):
            imported = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and not node.level:
            imported = [node.module]
        else:
            continue
        undeclared |= {
            f"{name} ({module.__name__})"
            for name in imported
            if (found := foreign(name)) and not found & declared
        }
if undeclared:
    sys.exit("build requirement not declared directly: " + ", ".join(sorted(undeclared)))
"""


def test_an_isolated_build_environment_provides_every_module_the_hooks_import() -> None:
    """Run both hooks through Hatchling's loaders with only the declared closure importable."""
    child = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            _CHILD,
            ROOT.as_posix(),
            json.dumps(sorted(_declared())),
            json.dumps(sorted(_provided())),
            json.dumps(_DECLARATION["tool"]["hatch"]["version"]),
            json.dumps(_hook_modules()),
        ],
        capture_output=True,
        check=False,
        text=True,
        timeout=120,
    )
    assert child.returncode == 0, child.stderr.strip().splitlines()[-1:]


def _hook_modules() -> dict[str, list[str]]:
    """Return each declared custom build hook's path and the modules its scoped helper imports."""
    build = _DECLARATION["tool"]["hatch"]["build"]
    tables = [
        build.get("hooks", {}),
        *(target.get("hooks", {}) for target in build["targets"].values()),
    ]
    declared = [table["custom"] for table in tables if "custom" in table]
    assert all("path" in hook for hook in declared), "a custom hook must declare its path"
    hooks = {hook["path"]: sorted(_scoped_imports(hook["path"])) for hook in declared}
    assert hooks, "no custom build hook is declared"
    assert all(hooks.values()), f"no {_HOOK_IMPORT} call found in {hooks}"
    return hooks


def _scoped_imports(path: str) -> set[str]:
    """Return the module names that one hook passes to its scoped helper, each a literal."""
    calls = [
        node
        for node in ast.walk(ast.parse((ROOT / path).read_text(encoding="utf-8")))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == _HOOK_IMPORT
    ]
    names = set()
    for call in calls:
        module = call.args[1] if len(call.args) == 2 else None
        assert isinstance(module, ast.Constant), ast.unparse(call)
        assert isinstance(module.value, str), ast.unparse(call)
        names.add(module.value)
    return names


def _declared() -> set[str]:
    """Return the distributions that `[build-system] requires` names."""
    return {
        canonicalize_name(Requirement(raw).name) for raw in _DECLARATION["build-system"]["requires"]
    }


def _provided() -> set[str]:
    """Return the distributions that the declared build requirements install, closure included."""
    pending = list(_declared())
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
