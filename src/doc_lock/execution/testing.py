from collections.abc import Mapping

from doc_lock.config_file._config_types import TestConfig
from doc_lock.execution.execution_types import EqualityTestResult, LineCountTestResult, Record, TestResult


def execute_test(test_config: TestConfig, records: Mapping[str, Record]) -> TestResult:
    records = {record_name: records[record_name] for record_name in test_config.records_names}
    equality_result = None
    line_count_result = None

    if test_config.equality:
        if len(records) < 2:
            raise ValueError(f"Test '{test_config.name}' with equality test must have at least 2 records")
        any_record = next(iter(records.values()))
        equality_result = EqualityTestResult(
            succeeded=all(any_record.filtered_lines == r.filtered_lines for r in records.values())
        )

    if test_config.line_count is not None:
        line_count_result = LineCountTestResult(
            succeeded=all(len(r.filtered_lines) == test_config.line_count for r in records.values())
        )

    return TestResult(
        test_config=test_config,
        records=records,
        equality_result=equality_result,
        line_count_result=line_count_result,
    )
