from collections.abc import Mapping, Sequence
from typing import Any


def _toml_to_test_tags(config_toml: Mapping[str, Any]) -> Sequence[str]:
    toml_test_tags = config_toml.get("test-tags")
    if toml_test_tags is None or toml_test_tags == []:
        return ["default"]
    if not isinstance(toml_test_tags, Sequence):
        raise TypeError("'.test-tags' was not a list")

    test_tags: list[str] = []
    for t in toml_test_tags:
        if not isinstance(t, str):
            raise TypeError(f"'test-tags' can only contain strings, but '{t}' wasn't")
        t = t.strip()
        if not t:
            raise ValueError("'test-tags' cannot be empty or only whitespaces")
        test_tags.append(t)
    return test_tags
