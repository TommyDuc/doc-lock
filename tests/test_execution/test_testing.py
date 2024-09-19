from collections.abc import Mapping
from dataclasses import replace

import pytest

from doc_lock.config_file._config_types import TestConfig
from doc_lock.execution.execution_types import EqualityTestResult, LineCountTestResult, Record, TestResult
from doc_lock.execution.testing import execute_test


@pytest.fixture()
def equality_test_config() -> TestConfig:
    return TestConfig(
        name="equality test",
        tags={"default"},
        equality=True,
        line_count=None,
        records_names={"r1", "r2"},
    )


@pytest.fixture()
def line_count_test_config() -> TestConfig:
    return TestConfig(
        name="line count test",
        tags={"default"},
        equality=False,
        line_count=4,
        records_names={"r1", "r2"},
    )


@pytest.fixture()
def same_line_records(crud_fs_record: Record) -> Mapping[str, Record]:
    record1 = replace(crud_fs_record, record_config=replace(crud_fs_record.record_config, name="r1"))
    record2 = replace(crud_fs_record, record_config=replace(crud_fs_record.record_config, name="r2"))
    return {"r1": record1, "r2": record2}


@pytest.fixture()
def different_line_records(same_line_records: Mapping[str, Record]) -> Mapping[str, Record]:
    record3 = replace(same_line_records["r1"], filtered_lines=["a", "b", "c"])
    assert same_line_records["r1"].filtered_lines != record3.filtered_lines
    return {**same_line_records, "r3": record3}


class Test_execute_test:
    def test_equality_same_lines(
        self, equality_test_config: TestConfig, same_line_records: Mapping[str, Record]
    ) -> None:
        result = execute_test(equality_test_config, same_line_records)
        assert result == TestResult(
            test_config=equality_test_config,
            records=same_line_records,
            equality_result=EqualityTestResult(succeeded=True),
            line_count_result=None,
        )

    def test_equality_same_lines_but_specific_records(
        self, equality_test_config: TestConfig, different_line_records: Mapping[str, Record]
    ) -> None:
        result = execute_test(equality_test_config, different_line_records)
        assert result == TestResult(
            test_config=equality_test_config,
            records={"r1": different_line_records["r1"], "r2": different_line_records["r2"]},
            equality_result=EqualityTestResult(succeeded=True),
            line_count_result=None,
        )

    def test_equality_different_lines(
        self, equality_test_config: TestConfig, different_line_records: Mapping[str, Record]
    ) -> None:
        equality_test_config = replace(equality_test_config, records_names={"r1", "r2", "r3"})
        result = execute_test(equality_test_config, different_line_records)
        assert result == TestResult(
            test_config=equality_test_config,
            records=different_line_records,
            equality_result=EqualityTestResult(succeeded=False),
            line_count_result=None,
        )

    def test_line_count_success(
        self, line_count_test_config: TestConfig, same_line_records: Mapping[str, Record]
    ) -> None:
        result = execute_test(line_count_test_config, same_line_records)
        assert result == TestResult(
            test_config=line_count_test_config,
            records=same_line_records,
            equality_result=None,
            line_count_result=LineCountTestResult(succeeded=True),
        )

    def test_line_count_success_but_specific_records(
        self, line_count_test_config: TestConfig, different_line_records: Mapping[str, Record]
    ) -> None:
        result = execute_test(line_count_test_config, different_line_records)
        assert result == TestResult(
            test_config=line_count_test_config,
            records={"r1": different_line_records["r1"], "r2": different_line_records["r2"]},
            equality_result=None,
            line_count_result=LineCountTestResult(succeeded=True),
        )

    def test_line_count_failure(
        self, line_count_test_config: TestConfig, same_line_records: Mapping[str, Record]
    ) -> None:
        line_count_test_config = replace(line_count_test_config, line_count=999)
        result = execute_test(line_count_test_config, same_line_records)
        assert result == TestResult(
            test_config=line_count_test_config,
            records=same_line_records,
            equality_result=None,
            line_count_result=LineCountTestResult(succeeded=False),
        )
