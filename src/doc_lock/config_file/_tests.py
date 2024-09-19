from collections.abc import Mapping
from typing import Any

from doc_lock.config_file._common import try_get_from_toml_dict
from doc_lock.config_file._config_types import TestConfig


def toml_to_tests(config_toml: Mapping[str, Any]) -> Mapping[str, TestConfig]:
    tests_toml = try_get_from_toml_dict(config_toml, "tests", dict)
    if not tests_toml:
        raise ValueError("Invalid '.tests'")

    return {k: _toml_to_test(k, v) for k, v in tests_toml.items()}


def _toml_to_test(name: str, test_toml: Mapping[str, Any]) -> TestConfig:
    description_toml = try_get_from_toml_dict(test_toml, "description", str)
    if description_toml is not None and not isinstance(description_toml, str):
        raise ValueError(f"Invalid '.tests.{name}.description': '{description_toml}'")

    tags_list = try_get_from_toml_dict(test_toml, "tags", list)
    tags_list = ["default"] if not tags_list else tags_list
    if not all(isinstance(s, str) for s in tags_list):
        raise ValueError(f"Invalid '.tests.{name}.tags': '{tags_list}'")
    tags_set = set(tags_list)
    if len(tags_set) != len(tags_list):
        raise ValueError(f"Invalid '.tests.{name}.tags', non-unique tags: '{tags_list}'")

    records_list = try_get_from_toml_dict(test_toml, "records", list)
    if not records_list:
        raise ValueError(f"Invalid '.tests.{name}.records': '{records_list}'")
    if not all(isinstance(s, str) for s in records_list):
        raise ValueError(f"Invalid '.tests.{name}.records': '{records_list}'")
    records_set = set(records_list)
    if len(records_set) != len(records_list):
        raise ValueError(f"Invalid '.tests.{name}.records', non-unique records: '{records_list}'")

    equality_toml = test_toml.get("equality")
    equality_toml = False if equality_toml is None else equality_toml
    if not isinstance(equality_toml, bool):
        raise ValueError(f"Invalid '.tests.{name}.equality': '{equality_toml}'")

    line_count_toml = test_toml.get("line-count")
    if line_count_toml is not None and not isinstance(line_count_toml, int):
        raise ValueError(f"Invalid '.tests.{name}.line-count': '{line_count_toml}'")
    if line_count_toml is not None and line_count_toml < 1:
        raise ValueError(
            f"Invalid '.tests.{name}.line-count, line-count must be greater than 1 but was {line_count_toml}"
        )

    return TestConfig(
        name=name,
        description=description_toml,
        tags=tags_set,
        records_names=records_set,
        equality=equality_toml,
        line_count=line_count_toml,
    )
