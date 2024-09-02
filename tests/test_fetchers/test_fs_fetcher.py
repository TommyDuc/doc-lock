from collections.abc import Sequence
from pathlib import Path
import pytest

from doc_lock.config_file._common import DocLockConfig, FileSystemSource, Record
from dataclasses import replace
from doc_lock.fetchers._fs_fetcher import _get_record_lines_by_source


class Test_get_record_lines_by_source:
    @pytest.fixture()
    def source_name(self, crud_fs_source: FileSystemSource) -> str:
        return crud_fs_source.name

    @pytest.fixture()
    def record_name(self, crud_fs_record: Record) -> str:
        return crud_fs_record.name

    @pytest.fixture()
    def crud_md_lines(dev_crud_md_path) -> Sequence[str]:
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

    def test_non_existing_record_raises_key_error(self, dev_config: DocLockConfig, source_name: str) -> None:
        with pytest.raises(KeyError):
            get_record_lines_by_source(config=dev_config, record_name="not-a-record", source_name=source_name)

    def test_non_existing_source_raises_key_error(self, dev_config: DocLockConfig, record_name: str) -> None:
        with pytest.raises(KeyError):
            get_record_lines_by_source(config=dev_config, record_name=record_name, source_name="not-a-source")

    def test_non_existing_file_raises_file_not_found_error(
        self, dev_config: DocLockConfig, source_name: str, record_name: str
    ) -> None:
        file_source = replace(dev_config.sources[source_name], path=Path("not/a/file"))
        dev_config = replace(dev_config, sources={source_name: file_source})
        with pytest.raises(FileNotFoundError):
            get_record_lines_by_source(config=dev_config, record_name=record_name, source_name=source_name)

    def test_happy_path(
        self, dev_config: DocLockConfig, crud_md_lines: Sequence[str], source_name: str, record_name: str
    ) -> None:
        returned_lines = get_record_lines_by_source(config=dev_config, record_name=record_name, source_name=source_name)
        assert crud_md_lines == returned_lines
