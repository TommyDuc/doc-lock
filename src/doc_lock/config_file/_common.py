from collections.abc import Mapping
from typing import Any, Type, TypeVar

_T = TypeVar("_T")


def try_get_from_toml_dict(toml_dict: Mapping[str, Any], key: str, type: Type[_T]) -> _T | None:
    o = toml_dict.get(key)
    if isinstance(o, type):
        return o
    return None
