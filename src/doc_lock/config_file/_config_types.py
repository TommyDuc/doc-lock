from collections.abc import Mapping, Sequence, Set
from pathlib import Path
from typing import Any, Literal, Type, TypeAlias, TypeVar

from pydantic.dataclasses import dataclass

T = TypeVar("T")


@dataclass(frozen=True, kw_only=True, slots=True)
class DocLockConfig:
    test_tags: Set[str]
    sources: Mapping[str, "FileSystemSourceConfig"]
    line_filters: Mapping[str, "LineFilterConfig"]
    records: Mapping[str, "RecordConfig"]
    tests: Mapping[str, "TestConfig"]


@dataclass(frozen=True, kw_only=True, slots=True)
class FileSystemSourceConfig:
    path: Path
    name: str
    description: str | None = None


@dataclass(frozen=True, slots=True)
class LineFilterConfig:
    name: str
    line_modifiers: Sequence["LineModifierConfig"]


@dataclass(frozen=True, slots=True)
class RangeLineModifierConfig:
    first_line: int | None = None
    last_line: int | None = None


@dataclass(frozen=True, slots=True)
class TrimLineModifierConfig:
    chars: str | None = None


@dataclass(frozen=True, slots=True)
class RemoveEmptyLineModifierConfig: ...


@dataclass(frozen=True, slots=True)
class SortLineModifierConfig:
    order: Literal["ascending", "descending"]


LineModifierConfig: TypeAlias = (
    RangeLineModifierConfig | TrimLineModifierConfig | RemoveEmptyLineModifierConfig | SortLineModifierConfig
)


@dataclass(frozen=True, kw_only=True, slots=True)
class RecordConfig:
    name: str
    sources: Set[str]
    filters: Sequence[str]
    path: Path
    description: str | None = None


@dataclass(frozen=True, kw_only=True, slots=True)
class TestConfig:
    name: str
    tags: Set[str]
    records: Set[str]
    equality: bool = False
    line_count: int | None = None
    description: str | None = None


def try_get_from_toml_dict(toml_dict: Mapping[str, Any], key: str, type: Type[T]) -> T | None:
    o = toml_dict.get(key)
    if isinstance(o, type):
        return o
    return None
