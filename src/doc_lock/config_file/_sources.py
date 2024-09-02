from collections.abc import Mapping
from pathlib import Path
from typing import Any

from doc_lock.config_file._common import try_get_from_toml_dict
from doc_lock.config_file._config_types import FileSystemSourceConfig


def toml_to_sources(relative_dir: Path, config_toml: Mapping[str, Any]) -> Mapping[str, FileSystemSourceConfig]:
    sources_toml = try_get_from_toml_dict(config_toml, "sources", dict)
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
) -> FileSystemSourceConfig:
    path_str = try_get_from_toml_dict(sources_toml, "path", str)
    description = try_get_from_toml_dict(sources_toml, "description", str)
    field_toml_path = f".sources.fs.{name}.path"

    if path_str is None:
        raise ValueError(f"Invalid field '{field_toml_path}'")
    if path_str == "":
        path_str = str(relative_dir)
    path = Path(path_str)
    if not path.is_absolute():
        path = relative_dir / path
    if not path.is_dir():
        raise NotADirectoryError(f"Field '{field_toml_path}' ({path}) is not a directory")

    return FileSystemSourceConfig(
        name=name,
        path=path,
        description=description,
    )
