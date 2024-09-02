from pathlib import Path

from doc_lock.config_file._config_types import DocLockConfig
from doc_lock.config_file._parsing import parse_config


class Test_parse_config:
    def test_dev(self, dev_config_file: Path, dev_config: DocLockConfig) -> None:
        configs = parse_config([dev_config_file])
        assert configs == [dev_config]
