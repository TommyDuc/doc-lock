from collections.abc import Sequence
from pathlib import Path

import pytest

from doc_lock.config_file._config_types import (
    FileSystemSourceConfig,
    LineFilterConfig,
    RangeLineModifierConfig,
    RecordConfig,
    RemoveEmptyLineModifierConfig,
    SortLineModifierConfig,
    TestConfig,
    TrimLineModifierConfig,
)
from doc_lock.config_file._parsing import DocLockConfig
from doc_lock.execution.execution_types import Record, RecordFile


@pytest.fixture()
def dev_resource_path(resource_path_root: Path) -> Path:
    return resource_path_root / "dev"


@pytest.fixture()
def dev_config_file(dev_resource_path: Path) -> Path:
    return dev_resource_path / "dev.toml"


@pytest.fixture()
def dev_crud_md_path(dev_resource_path: Path) -> Path:
    p = dev_resource_path / "crud.md"
    return p


@pytest.fixture()
def crud_fs_source(dev_resource_path: Path) -> FileSystemSourceConfig:
    return FileSystemSourceConfig(
        name="crud-api-documentation",
        description="Some external API from another silo in the organization",
        path=dev_resource_path.absolute(),
    )


@pytest.fixture()
def crud_fs_record_config() -> RecordConfig:
    return RecordConfig(
        name="crud-api-reference",
        description="The CRUD routes from the documentation",
        source_name="crud-api-documentation",
        filters=["doc-crud", "sort"],
        path=Path("crud.md"),
    )


@pytest.fixture()
def dev_config(crud_fs_source: FileSystemSourceConfig, crud_fs_record_config: RecordConfig) -> DocLockConfig:
    return DocLockConfig(
        test_tags={
            "crud",
            "documentation",
        },
        sources={
            crud_fs_source.name: crud_fs_source,
        },
        line_filters={
            "doc-crud": LineFilterConfig(
                name="doc-crud",
                line_modifiers=[
                    RangeLineModifierConfig(5, 10),
                    TrimLineModifierConfig('"'),
                    RemoveEmptyLineModifierConfig(),
                    SortLineModifierConfig("ascending"),
                    SortLineModifierConfig("descending"),
                ],
            ),
            "sort": LineFilterConfig(
                name="sort",
                line_modifiers=[SortLineModifierConfig("ascending")],
            ),
        },
        records={
            crud_fs_record_config.name: crud_fs_record_config,
        },
        tests={
            "crud-routes": TestConfig(
                name="crud-routes",
                description="Insure the CRUD routes from the documentation are the same than in the code",
                tags={"documentation", "crud"},
                records_names={"crud-api-reference", "code-crud-routes"},
                equality=True,
                line_count=4,
            ),
        },
    )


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
def crud_md_filtered_lines() -> Sequence[str]:
    return [
        "api/v1/create",
        "api/v1/delete",
        "api/v1/read",
        "api/v1/update",
    ]


@pytest.fixture()
def crud_fs_record_file(crud_fs_record_config: RecordConfig, crud_md_lines: Sequence[str]) -> RecordFile:
    return RecordFile(
        file_lines=crud_md_lines,
        record_name=crud_fs_record_config.name,
        source_name=crud_fs_record_config.source_name,
    )


@pytest.fixture()
def crud_fs_record(
    crud_fs_record_config: RecordConfig, crud_fs_record_file: RecordFile, crud_md_filtered_lines: Sequence[str]
) -> Record:
    return Record(
        filtered_lines=crud_md_filtered_lines,
        record_config=crud_fs_record_config,
        record_file=crud_fs_record_file,
    )
