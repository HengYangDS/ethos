"""Every Pydantic schema in the product builds from names its module holds at runtime."""

import pkgutil
from importlib import import_module

from pydantic import BaseModel
from pydantic import TypeAdapter

import ethos


def _descendants(root: type[BaseModel]) -> set[type[BaseModel]]:
    children = set(root.__subclasses__())
    return children.union(*(_descendants(child) for child in children))


def _builds(schema: type[BaseModel] | TypeAdapter[object]) -> bool:
    rebuild = schema.rebuild if isinstance(schema, TypeAdapter) else schema.model_rebuild
    return rebuild(raise_errors=False) is not False


def test_every_model_and_module_adapter_builds_its_schema() -> None:
    """A field type imported for type checking only leaves its schema unbuilt until first use.

    Ruff moves an annotation-only import into a type-checking block unless its carrier exempts the
    module or names the model's root as runtime-evaluated; a schema listed here needs one of them.
    """
    found = pkgutil.walk_packages(ethos.__path__, "ethos.")
    modules = [import_module(module.name) for module in found]
    models = {
        f"{model.__module__}.{model.__qualname__}": model
        for model in _descendants(BaseModel)
        if model.__module__.startswith("ethos.")
    }
    adapters = {
        f"{module.__name__}.{name}": value
        for module in modules
        for name, value in vars(module).items()
        if isinstance(value, TypeAdapter)
    }
    assert models
    assert adapters
    schemas = (models | adapters).items()
    assert sorted(name for name, schema in schemas if not _builds(schema)) == []
