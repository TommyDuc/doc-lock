from pathlib import Path

import pytest

from doc_lock.config_file._config_types import (
    FileSystemSource,
    LineFilter,
    RangeLineModifier,
    Record,
    RemoveEmptyLineModifier,
    SortLineModifier,
    Test,
    TrimLineModifier,
)
from doc_lock.config_file._parsing import DocLockConfig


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
def crud_fs_source(dev_resource_path: Path) -> FileSystemSource:
    return FileSystemSource(
        name="crud-api-documentation",
        description="Some external API from another silo in the organization",
        path=dev_resource_path.absolute(),
    )


@pytest.fixture()
def crud_fs_record() -> Record:
    return Record(
        name="crud-api-reference",
        description="The CRUD routes from the documentation",
        sources={"crud-api-documentation"},
        filters=["doc-crud", "sort"],
        path=Path("crud.md"),
    )


@pytest.fixture()
def dev_config(crud_fs_source: FileSystemSource, crud_fs_record: Record) -> DocLockConfig:
    return DocLockConfig(
        test_tags={
            "crud",
            "documentation",
        },
        sources={
            crud_fs_source.name: crud_fs_source,
        },
        line_filters={
            "doc-crud": LineFilter(
                name="doc-crud",
                line_modifiers=[
                    RangeLineModifier(5, 10),
                    TrimLineModifier('"'),
                    RemoveEmptyLineModifier(),
                    SortLineModifier("ascending"),
                    SortLineModifier("descending"),
                ],
            ),
            "sort": LineFilter(
                name="sort",
                line_modifiers=[SortLineModifier("ascending")],
            ),
        },
        records={
            crud_fs_record.name: crud_fs_record,
        },
        tests={
            "crud-routes": Test(
                name="crud-routes",
                description="Insure the CRUD routes from the documentation are the same than in the code",
                tags={"documentation", "crud"},
                records={"crud-api-reference", "code-crud-routes"},
                equality=True,
                line_count=4,
            ),
        },
    )
