from collections.abc import Mapping, Sequence
from pathlib import Path
import tomllib
from typing import Any

from doc_lock.config_file._common import DocLockConfig
from doc_lock.config_file._filters import _toml_to_line_filters
from doc_lock.config_file._record import _toml_to_records
from doc_lock.config_file._sources import _toml_to_sources
from doc_lock.config_file._test_tags import _toml_to_test_tags
from doc_lock.config_file._tests import _toml_to_tests


def parse_config(config_paths: Sequence[Path]) -> Sequence[DocLockConfig]:
    configs_path_str = [(p, p.read_text()) for p in config_paths]
    configs_path_toml = [(p, tomllib.loads(s)) for p, s in configs_path_str]
    return [_toml_to_config(p.parent, c) for p, c in configs_path_toml]


def _toml_to_config(relative_dir: Path, config_toml: Mapping[str, Any]) -> DocLockConfig:
    return DocLockConfig(
        test_tags=_toml_to_test_tags(config_toml),
        sources=_toml_to_sources(relative_dir, config_toml),
        line_filters=_toml_to_line_filters(config_toml),
        records=_toml_to_records(config_toml),
        tests=_toml_to_tests(config_toml),
    )
