from collections.abc import Sequence

import pytest

from doc_lock.config_file._config_types import DocLockConfig, FileSystemSourceConfig, RecordConfig
from doc_lock.execution.execution_types import RecordFile
from doc_lock.fetchers._fs_fetcher import fetch_fs_records


@pytest.fixture()
def source_name(crud_fs_source: FileSystemSourceConfig) -> str:
    return crud_fs_source.name


@pytest.fixture()
def record_name(crud_fs_record: RecordConfig) -> str:
    return crud_fs_record.name


@pytest.fixture()
def crud_md_lines() -> Sequence[str]:
    return [
        "# Some CRUD implementation",
        "",
        'CRUD means "Create, Read, Update, Delete".',
        "",
        "It's a common API concept. CRUDs are cool. We should all love CRUDs.",
        "",
        "## API routes",
        "",
        "* api/v1/create",
        "* api/v1/read",
        "* api/v1/update",
        "* api/v1/delete",
    ]


@pytest.fixture()
def crud_md_record_file(source_name: str, record_name: str, crud_md_lines: Sequence[str]) -> RecordFile:
    return RecordFile(record=record_name, source=source_name, file_lines=crud_md_lines)


class Test_fetch_fs_records:
    def test_happy_path(self, dev_config: DocLockConfig, crud_md_record_file: RecordFile) -> None:
        returned = fetch_fs_records(dev_config)
        assert returned == {crud_md_record_file.key: crud_md_record_file}
