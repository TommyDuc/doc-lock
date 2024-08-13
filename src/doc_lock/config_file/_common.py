from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Type, TypeVar
from pydantic.dataclasses import dataclass

T = TypeVar("T")


@dataclass(frozen=True, kw_only=True, slots=True)
class DocLockConfig:
    test_tags: Sequence[str]
    sources: Mapping[str, "FileSystemSource"]


@dataclass(frozen=True, kw_only=True, slots=True)
class FileSystemSource:
    path: Path
    name: str
    description: str | None = None


def _try_get_from_toml_dict(toml_dict: Mapping[str, Any], key: str, type: Type[T]) -> T | None:
    o = toml_dict.get(key)
    if isinstance(o, type):
        return o
    return None
