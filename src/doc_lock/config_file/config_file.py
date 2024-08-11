from collections.abc import Mapping, Sequence
from pathlib import Path
import tomllib
from typing import Any, Type
from typing_extensions import TypeVar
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


def parse_config(config_paths: Sequence[Path]) -> Sequence[DocLockConfig]:
    configs_path_str = [(p, p.read_text()) for p in config_paths]
    configs_path_toml = [(p, tomllib.loads(s)) for p, s in configs_path_str]
    return [_toml_to_config(p.parent, c) for p, c in configs_path_toml]


def _toml_to_config(relative_dir: Path, config_toml: Mapping[str, Any]) -> DocLockConfig:
    return DocLockConfig(test_tags=_toml_to_test_tags(config_toml), sources=_toml_to_sources(relative_dir, config_toml))


def _toml_to_test_tags(config_toml: Mapping[str, Any]) -> Sequence[str]:
    toml_test_tags = config_toml.get("test-tags")
    if toml_test_tags is None or toml_test_tags == []:
        return ["default"]
    if not isinstance(toml_test_tags, Sequence):
        raise TypeError("'.test-tags' was not a list")

    test_tags: list[str] = []
    for t in toml_test_tags:
        if not isinstance(t, str):
            raise TypeError(f"'test-tags' can only contain strings, but '{t}' wasn't")
        t = t.strip()
        if not t:
            raise ValueError("'test-tags' cannot be empty or only whitespaces")
        test_tags.append(t)
    return test_tags


def _toml_to_sources(relative_dir: Path, config_toml: Mapping[str, Any]) -> Mapping[str, FileSystemSource]:
    sources_toml = _try_get_from_toml_dict(config_toml, "sources", dict)
    if sources_toml is None:
        raise TypeError("Invalid field '.sources'")

    fs_sources_toml = sources_toml.get("fs")
    if fs_sources_toml is None:
        fs_sources_toml = {}
    if not isinstance(fs_sources_toml, Mapping):
        raise TypeError("Invalid field '.sources.fs'")

    fs_sources = {k: _toml_sources_to_file_system_source(relative_dir, k, v) for k, v in fs_sources_toml.items()}

    return fs_sources


def _toml_sources_to_file_system_source(
    relative_dir: Path, name: str, sources_toml: Mapping[str, Any]
) -> FileSystemSource:
    path_str = _try_get_from_toml_dict(sources_toml, "path", str)
    description = _try_get_from_toml_dict(sources_toml, "description", str)
    field_toml_path = f".sources.fs.{name}.path"

    if path_str is None:
        raise ValueError(f"Invalid field '{field_toml_path}'")
    path = Path(path_str)
    if not path.is_absolute():
        path = relative_dir / path
    if not path.is_dir():
        raise NotADirectoryError(f"Field '{field_toml_path}' ({path}) is not a directory")

    return FileSystemSource(
        name=name,
        path=path,
        description=description,
    )


def _try_get_from_toml_dict(toml_dict: Mapping[str, Any], key: str, type: Type[T]) -> T | None:
    o = toml_dict.get(key)
    if isinstance(o, type):
        return o
    return None
