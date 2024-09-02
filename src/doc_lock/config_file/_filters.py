import re
from collections.abc import Mapping
from typing import Any

from doc_lock.config_file._common import try_get_from_toml_dict
from doc_lock.config_file._config_types import (
    LineFilterConfig,
    LineModifierConfig,
    RangeLineModifierConfig,
    RemoveEmptyLineModifierConfig,
    SortLineModifierConfig,
    TrimLineModifierConfig,
)


def toml_to_line_filters(config_toml: Mapping[str, Any]) -> Mapping[str, LineFilterConfig]:
    filters_toml = try_get_from_toml_dict(config_toml, "filters", dict)
    if not filters_toml:
        raise TypeError("Invalid field '.filters'")

    return {k: _toml_line_filters_to_line_filter(k, v) for k, v in filters_toml.items()}


def _toml_line_filters_to_line_filter(name: str, line_filters_toml: Mapping[str, Any]) -> LineFilterConfig:
    filters_field_toml = try_get_from_toml_dict(line_filters_toml, "lines-modifiers", list)
    if not filters_field_toml:
        raise TypeError(f"Invalid field: '.filters.{name}.lines-modifiers'")
    return LineFilterConfig(name, [_toml_line_modifier_to_line_modifier(m) for m in filters_field_toml])


def _toml_line_modifier_to_line_modifier(toml_modifier: Any) -> LineModifierConfig:
    if not isinstance(toml_modifier, str):
        raise TypeError("Invalid line modifier")
    match = re.match(r"^((?:\w|-)+)(?:\:\s+(.*))?$", toml_modifier)
    if not match:
        raise ValueError(f"Invalid line modifier: '{toml_modifier}'")

    key = match.group(1)
    value = match.group(2)
    match key:
        case "range":
            return _parse_range(value)
        case "trim":
            return _parse_trim(value)
        case "remove-empty":
            return RemoveEmptyLineModifierConfig()
        case "sort-ascending":
            return SortLineModifierConfig("ascending")
        case "sort-descending":
            return SortLineModifierConfig("descending")
        case _:
            raise ValueError(f"Invalid line modifier: '{key}'")


def _parse_range(value: str) -> RangeLineModifierConfig:
    if not value:
        raise ValueError(f"Invalid range line modifier: '{value}'")
    left_right_match = re.match(r"^([0-9]+)?:([0-9]+)?$", value)
    if not left_right_match:
        raise ValueError(f"Invalid range line-modifier: '{value}'")

    first_line_str = left_right_match.group(1)
    last_line_str = left_right_match.group(2)
    first_line = int(first_line_str) if first_line_str is not None else None
    last_line = int(last_line_str) if last_line_str is not None else None

    if first_line is not None and last_line is not None and first_line >= last_line:
        raise ValueError(f"first line must be before last line in range line modifier: '{value}'")

    return RangeLineModifierConfig(first_line, last_line)


def _parse_trim(value: str | None) -> TrimLineModifierConfig:
    value = None if value == "" else value
    return TrimLineModifierConfig(value)
