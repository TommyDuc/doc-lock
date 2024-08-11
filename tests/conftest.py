from pathlib import Path
import pytest

from doc_lock.config_file.config_file import DocLockConfig

@pytest.fixture()
def dev_config_file(resource_path_root: Path) -> Path:
    return resource_path_root / "dev.toml"


@pytest.fixture()
def dev_config() -> DocLockConfig:
    return DocLockConfig(
        test_tags = [
            "crud",
            "documentation",
        ]
    )