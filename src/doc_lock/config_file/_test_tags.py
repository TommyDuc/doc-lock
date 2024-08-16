from collections.abc import Mapping, Sequence, Set
from typing import Any


def _toml_to_test_tags(config_toml: Mapping[str, Any]) -> Set[str]:
    toml_test_tags = config_toml.get("test-tags")
    if toml_test_tags is None or toml_test_tags == []:
        return {"default"}
    if not isinstance(toml_test_tags, Sequence):
        raise TypeError("'.test-tags' was not a list")

    test_tags_list: list[str] = []
    for t in toml_test_tags:
        if not isinstance(t, str):
            raise TypeError(f"'.test-tags' can only contain strings, but '{t}' wasn't")
        t = t.strip()
        if not t:
            raise ValueError("'.test-tags' cannot be empty or only whitespaces")
        test_tags_list.append(t)

    test_tags_set = set(test_tags_list)
    if len(test_tags_set) != len(test_tags_list):
        raise ValueError(f"Invalid '.test-tags', non-unique elements: '{test_tags_list}'")

    return test_tags_set
