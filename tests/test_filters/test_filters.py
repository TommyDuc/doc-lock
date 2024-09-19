from collections.abc import Sequence

import pytest

from doc_lock.config_file._config_types import (
    LineFilterConfig,
    LineModifierConfig,
    RangeLineModifierConfig,
    RemoveEmptyLineModifierConfig,
    SortLineModifierConfig,
    TrimLineModifierConfig,
)
from doc_lock.filters._common import (
    _apply_modifiers,
    apply_line_filters,
    apply_range_modifier,
    apply_remove_empty_lines_modifier,
    apply_sort_modifier,
    apply_trim_modifier,
)


@pytest.fixture()
def lines() -> Sequence[str]:
    return [" ", "a,,,", "b", " c ", " d", "e "]


@pytest.fixture()
def modifiers() -> Sequence[LineModifierConfig]:
    return [
        TrimLineModifierConfig(),
        TrimLineModifierConfig(chars=", "),
        RemoveEmptyLineModifierConfig(),
        SortLineModifierConfig(order="ascending"),
        RangeLineModifierConfig(2, 4),
    ]


class Test_apply_line_filters:
    def test_empty(self) -> None:
        assert apply_line_filters([], []) == []

    def test_happy_path(self, lines: Sequence[str], modifiers: Sequence[LineModifierConfig]) -> None:
        filters = [LineFilterConfig("1", modifiers[:2]), LineFilterConfig("2", modifiers[2:])]
        returned = apply_line_filters(lines, filters)
        assert returned == ["b", "c", "d"]


class Test_apply_modifiers:
    def test_empty(self) -> None:
        assert _apply_modifiers([], []) == []

    def test_happy_path(self, lines: Sequence[str], modifiers: Sequence[LineModifierConfig]) -> None:
        returned = _apply_modifiers(lines, modifiers)
        assert returned == ["b", "c", "d"]


class Test_apply_sort_modifier:
    def test_no_lines(self) -> None:
        assert apply_sort_modifier([], SortLineModifierConfig(order="ascending")) == []
        assert apply_sort_modifier([], SortLineModifierConfig(order="descending")) == []

    def test_sort_ascending(self) -> None:
        lines = ["b", "a", "c"]
        assert apply_sort_modifier(lines, SortLineModifierConfig(order="ascending")) == ["a", "b", "c"]

    def test_sort_descending(self) -> None:
        lines = ["b", "a", "c"]
        assert apply_sort_modifier(lines, SortLineModifierConfig(order="descending")) == ["c", "b", "a"]


class Test_apply_remove_empty_lines_modifier:
    def test_no_lines(self) -> None:
        assert apply_remove_empty_lines_modifier([], RemoveEmptyLineModifierConfig()) == []

    def test_happy_path(self) -> None:
        lines = ["", "a", " ", "", "\t", "\n"]
        assert apply_remove_empty_lines_modifier(lines, RemoveEmptyLineModifierConfig()) == ["a", " ", "\t", "\n"]


class Test_apply_range_modifier:
    @pytest.mark.parametrize(
        ["lines", "first_line", "last_line"],
        [
            ([], None, None),
            ([], 0, 0),
            ([], 1, 1),
            (["a"], 1, 2),
            (["a"], -2, 1),
            (["a"], 1, -1),
            (["a"], 0, 1),
            (["a", "b"], 1, 3),
        ],
    )
    def test_index_error(self, lines: list[str], first_line: int, last_line: int) -> None:
        with pytest.raises(IndexError):
            apply_range_modifier(lines, RangeLineModifierConfig(first_line, last_line))

    @pytest.mark.parametrize(
        ["lines", "first_line", "last_line", "expected"],
        [
            (["a"], 1, 1, ["a"]),
            (["a"], None, None, ["a"]),
            (["a", "b"], 1, 1, ["a"]),
            (["a", "b"], 2, 2, ["b"]),
            (["a", "b"], None, None, ["a", "b"]),
            (["a", "b", "c"], 2, 2, ["b"]),
            (["a", "b", "c"], 1, 2, ["a", "b"]),
            (["a", "b", "c"], 2, 3, ["b", "c"]),
        ],
    )
    def test_happy_path(self, lines: list[str], first_line: int, last_line: int, expected: list[str]) -> None:
        returned = apply_range_modifier(lines, RangeLineModifierConfig(first_line, last_line))
        assert expected == returned


class Test_apply_trim_modifier:
    def test_no_lines(self) -> None:
        assert apply_trim_modifier([], TrimLineModifierConfig()) == []
        assert apply_trim_modifier([], TrimLineModifierConfig(" ")) == []

    def test_default_trim(self) -> None:
        assert apply_trim_modifier([" a ", " b", "c "], TrimLineModifierConfig()) == ["a", "b", "c"]

    def test_non_default_trim(self) -> None:
        assert apply_trim_modifier([" \t\n", " a "], TrimLineModifierConfig(" \n\t")) == ["", "a"]
