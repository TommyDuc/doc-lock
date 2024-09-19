from collections.abc import Mapping, Sequence
from typing import TypeAlias

from pydantic.dataclasses import dataclass

from doc_lock.config_file._config_types import DocLockConfig, RecordConfig, TestConfig


@dataclass(frozen=True, slots=True)
class Record:
    record_config: RecordConfig
    record_file: "RecordFile"
    filtered_lines: Sequence[str]

    @property
    def name(self) -> str:
        return self.record_config.name


@dataclass(frozen=True, slots=True)
class EqualityTestResult:
    succeeded: bool


@dataclass(frozen=True, slots=True)
class LineCountTestResult:
    succeeded: bool


RecordFileKey: TypeAlias = tuple[str, str]


@dataclass(frozen=True, slots=True)
class RecordFile:
    record_name: str
    source_name: str
    file_lines: Sequence[str]

    @property
    def key(self) -> RecordFileKey:
        return (self.record_name, self.source_name)


@dataclass(frozen=True, slots=True)
class TestResult:
    test_config: TestConfig
    records: Mapping[str, Record]
    equality_result: EqualityTestResult | None
    line_count_result: LineCountTestResult | None

    @property
    def test_name(self) -> str:
        return self.test_config.name


