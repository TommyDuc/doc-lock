from collections.abc import Mapping, Sequence, Set
from pathlib import Path
from typing import Any, Literal, Type, TypeAlias, TypeVar
from pydantic.dataclasses import dataclass

T = TypeVar("T")


@dataclass(frozen=True, kw_only=True, slots=True)
class DocLockConfig:
    test_tags: Sequence[str]
    sources: Mapping[str, "FileSystemSource"]
    line_filters: Mapping[str, "LineFilter"]
    records: Mapping[str, "Record"]


@dataclass(frozen=True, kw_only=True, slots=True)
class FileSystemSource:
    path: Path
    name: str
    description: str | None = None


@dataclass(frozen=True, slots=True)
class LineFilter:
    name: str
    line_modifiers: Sequence["LineModifier"]


@dataclass(frozen=True, slots=True)
class RangeLineModifier:
    first_line: int | None
    last_line: int | None


@dataclass(frozen=True, slots=True)
class TrimLineModifier:
    chars: str | None


@dataclass(frozen=True, slots=True)
class RemoveEmptyLineModifier: ...


@dataclass(frozen=True, slots=True)
class SortLineModifier:
    order: Literal["ascending", "descending"]


LineModifier: TypeAlias = RangeLineModifier | TrimLineModifier | RemoveEmptyLineModifier | SortLineModifier


@dataclass(frozen=True, kw_only=True, slots=True)
class Record:
    name: str
    sources: Set[str]
    filters: Set[str]
    path: Path
    description: str | None = None


def _try_get_from_toml_dict(toml_dict: Mapping[str, Any], key: str, type: Type[T]) -> T | None:
    o = toml_dict.get(key)
    if isinstance(o, type):
        return o
    return None
