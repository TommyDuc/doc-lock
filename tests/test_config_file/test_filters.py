import pytest

from doc_lock.config_file._config_types import RangeLineModifier
from doc_lock.config_file._filters import _parse_range


class Test_parse_range:
    def test_happy_path(self) -> None:
        assert _parse_range("5:10") == RangeLineModifier(5, 10)
        assert _parse_range("5:") == RangeLineModifier(5, None)
        assert _parse_range(":10") == RangeLineModifier(None, 10)
        assert _parse_range(":") == RangeLineModifier(None, None)

    @pytest.mark.parametrize(
        "value",
        [None, "", " ", "\t", "\n", "\n\t", "-1:", ":-1", "-1:-1", "0:0", "-1:1", "1:-1", "5,1"],
    )
    def test_invalid_value(self, value: str) -> None:
        with pytest.raises(ValueError):
            _parse_range(value)
