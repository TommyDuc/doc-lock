from collections.abc import Mapping

from doc_lock.config_file._config_types import DocLockConfig, FileSystemSourceConfig
from doc_lock.execution.execution_types import RecordFile, RecordFileKey


def fetch_fs_records(config: DocLockConfig) -> Mapping[RecordFileKey, RecordFile]:
    records_file: dict[RecordFileKey, RecordFile] = {}
    for record in config.records.values():
        source_name = record.source
        source = config.sources[source_name]
        if not isinstance(source, FileSystemSourceConfig):
            continue
        file_path = (source.path / record.path).absolute()
        if not file_path.is_file():
            raise FileNotFoundError(
                f"File made of record '{record.name}' from source '{source_name}' doesn't exist at '{file_path}'"
            )
        with open(file_path) as f:
            file_lines = [line.rstrip("\n") for line in f.readlines()]
        record_file = RecordFile(
            record=record.name,
            source=source.name,
            file_lines=file_lines,
        )
        records_file[record_file.key] = record_file
    return records_file
