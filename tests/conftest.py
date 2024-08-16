from pathlib import Path
import pytest

from doc_lock.config_file._parsing import DocLockConfig
from doc_lock.config_file._common import (
    FileSystemSource,
    LineFilter,
    RangeLineModifier,
    Record,
    TrimLineModifier,
    RemoveEmptyLineModifier,
    SortLineModifier,
)


@pytest.fixture()
def dev_config_file(resource_path_root: Path) -> Path:
    return resource_path_root / "dev.toml"


@pytest.fixture()
def dev_config(resource_path_root: Path) -> DocLockConfig:
    return DocLockConfig(
        test_tags=[
            "crud",
            "documentation",
        ],
        sources={
            "crud-api-documentation": FileSystemSource(
                name="crud-api-documentation",
                description="Some external API from another silo in the organization",
                path=resource_path_root.absolute() / "dev_fs",
            ),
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
            "crud-api-reference": Record(
                name="crud-api-reference",
                description="The CRUD routes from the documentation",
                sources={"crud-api-documentation"},
                filters={"doc-crud", "sort"},
                path=Path("crud.md"),
            ),
        },
    )
