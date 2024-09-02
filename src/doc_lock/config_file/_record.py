from collections.abc import Mapping
from pathlib import Path
from typing import Any

from doc_lock.config_file._common import try_get_from_toml_dict
from doc_lock.config_file._config_types import RecordConfig


def toml_to_records(config_toml: Mapping[str, Any]) -> Mapping[str, RecordConfig]:
    filters_toml = try_get_from_toml_dict(config_toml, "records", dict)
    if not filters_toml:
        raise ValueError("Invalid field '.records'")

    return {k: _toml_to_record(k, v) for k, v in filters_toml.items()}


def _toml_to_record(name: str, record_toml: Mapping[str, Any]) -> RecordConfig:
    description_toml = record_toml.get("description")
    if description_toml is not None and not isinstance(description_toml, str):
        raise ValueError(f"Invalid '.records.{name}.description': '{description_toml}'")

    sources_list_toml = try_get_from_toml_dict(record_toml, "sources", list)
    if sources_list_toml is None or not all(isinstance(s, str) for s in sources_list_toml):
        raise ValueError(f"Invalid .records.{name}.sources, must be a list of strings: '{sources_list_toml}'")
    sources_set = set(sources_list_toml)
    if len(sources_set) != len(sources_list_toml):
        raise ValueError(f"Invalid .records.{name}.sources, non-unique elements: '{sources_list_toml}'")

    filters_list_toml = try_get_from_toml_dict(record_toml, "filters", list)
    if filters_list_toml is None or not all(isinstance(s, str) for s in filters_list_toml):
        raise ValueError(f"Invalid .records.{name}.filters, must be a list of strings: '{filters_list_toml}'")

    path_toml = try_get_from_toml_dict(record_toml, "path", str)
    if not path_toml:
        raise ValueError(f"Invalid .records.{name}.path, must be a string: '{path_toml}'")

    return RecordConfig(
        name=name,
        description=description_toml,
        sources=sources_set,
        filters=filters_list_toml,
        path=Path(path_toml),
    )
