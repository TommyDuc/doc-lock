from pathlib import Path

from doc_lock.config_file.config_file import DocLockConfig, _try_get_from_toml_dict, parse_config


class Test_parse_config:
    def test_dev(self, dev_config_file: Path, dev_config: DocLockConfig) -> None:
        configs = parse_config([dev_config_file])
        assert configs == [dev_config]


def test_try_get_from_toml_dict() -> None:
    d = {"foo": "bar"}

    existing_str = _try_get_from_toml_dict(d, "foo", str)
    existing_int = _try_get_from_toml_dict(d, "foo", int)
    not_existing_str = _try_get_from_toml_dict(d, "baz", str)
    not_existing_int = _try_get_from_toml_dict(d, "baz", int)

    assert existing_str == "bar"
    assert existing_int is None
    assert not_existing_str is None
    assert not_existing_int is None
