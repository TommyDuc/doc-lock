import pytest

from doc_lock.config_file._config_types import RangeLineModifierConfig
from doc_lock.config_file._filters import _parse_range


class Test_parse_range:
    def test_happy_path(self) -> None:
        assert _parse_range("5:10") == RangeLineModifierConfig(5, 10)
        assert _parse_range("5:") == RangeLineModifierConfig(5, None)
        assert _parse_range(":10") == RangeLineModifierConfig(None, 10)
        assert _parse_range(":") == RangeLineModifierConfig(None, None)

    @pytest.mark.parametrize(
        "value",
        [None, "", " ", "\t", "\n", "\n\t", "-1:", ":-1", "-1:-1", "0:0", "-1:1", "1:-1", "5,1"],
    )
    def test_invalid_value(self, value: str) -> None:
        with pytest.raises(ValueError):
            _parse_range(value)
