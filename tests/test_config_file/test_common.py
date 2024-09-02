from doc_lock.config_file._config_types import try_get_from_toml_dict


def test_try_get_from_toml_dict() -> None:
    d = {"foo": "bar"}

    existing_str = try_get_from_toml_dict(d, "foo", str)
    existing_int = try_get_from_toml_dict(d, "foo", int)
    not_existing_str = try_get_from_toml_dict(d, "baz", str)
    not_existing_int = try_get_from_toml_dict(d, "baz", int)

    assert existing_str == "bar"
    assert existing_int is None
    assert not_existing_str is None
    assert not_existing_int is None
