from collections.abc import Sequence

from doc_lock.config_file._config_types import (
    RangeLineModifierConfig,
    RemoveEmptyLineModifierConfig,
    SortLineModifierConfig,
    TrimLineModifierConfig,
)


def apply_sort_modifier(lines: Sequence[str], sort_modifier: SortLineModifierConfig) -> Sequence[str]:
    return sorted(lines, reverse=sort_modifier.order == "descending")


def apply_remove_empty_lines_modifier(
    lines: Sequence[str], empty_modifier: RemoveEmptyLineModifierConfig
) -> Sequence[str]:
    del empty_modifier
    return [line for line in lines if line != ""]


def apply_range_modifier(lines: Sequence[str], range_modifier: RangeLineModifierConfig) -> Sequence[str]:
    length = len(lines)
    first_index = 0 if range_modifier.first_line is None else range_modifier.first_line - 1
    last_index = length if range_modifier.last_line is None else range_modifier.last_line

    if first_index < 0:
        raise IndexError(f"first line of range modifier must be at least 1 but was {range_modifier.first_line}")
    if last_index < 0:
        raise IndexError(f"last line of range modifier must be at least 1 but was {range_modifier.last_line}")
    if first_index >= length or last_index > length:
        raise IndexError(
            f"range modifier has invalid range for {length} lines for range {range_modifier.first_line} to {range_modifier.last_line}",
        )

    return lines[first_index:last_index]


def apply_trim_modifier(lines: Sequence[str], trim_modifier: TrimLineModifierConfig) -> Sequence[str]:
    return [line.strip(trim_modifier.chars) for line in lines]
