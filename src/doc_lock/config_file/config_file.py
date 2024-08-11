from collections.abc import Mapping, Sequence
from pathlib import Path
import tomllib
from typing import Any, Type
from typing_extensions import TypeVar
from pydantic.dataclasses import dataclass

T = TypeVar("T")

@dataclass(frozen=True)
class DocLockConfig:
    test_tags: Sequence[str]


def parse_config(config_paths: Sequence[Path]) -> Sequence[DocLockConfig]:
    configs_str = [f.read_text() for f in config_paths]
    configs_toml = [tomllib.loads(s) for s in configs_str]
    return [_toml_to_config(c) for c in configs_toml]


def _toml_to_config(config_toml: Mapping[str, Any]) -> DocLockConfig:
    return DocLockConfig(test_tags=_toml_to_test_tags(config_toml))


def _toml_to_test_tags(config_toml: Mapping[str, Any]) -> Sequence[str]:
    toml_test_tags = config_toml.get("test-tags")
    if toml_test_tags is None or toml_test_tags == []:
        return ["default"]
    if not isinstance(toml_test_tags, Sequence):
        raise TypeError("'test-tags' was not a list")

    test_tags: list[str] = []
    for t in toml_test_tags:
        if not isinstance(t, str):
            raise TypeError(f"'test-tags' can only contain strings, but '{t}' wasn't")
        t = t.strip()
        if not t:
            raise ValueError("'test-tags' cannot be empty or only whitespaces")
        test_tags.append(t)
    return test_tags


def _try_get_from_toml_dict(toml_dict: Mapping[str, Any], key: str, type: Type[T]) -> T | None:
    o = toml_dict.get(key)
    if isinstance(o, type):
        return o
    return None
