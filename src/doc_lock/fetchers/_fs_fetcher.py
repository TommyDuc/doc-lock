from collections.abc import Collection, Mapping, Sequence

from doc_lock.config_file._config_types import DocLockConfig


def get_record_lines(
    config: DocLockConfig, record_name: str, sources_name: Collection[str]
) -> Mapping[str, Sequence[str]]:
    if record_name not in config.records:
        raise KeyError(f"Could not find record '{record_name}'")
    return {source_name: _get_record_lines_by_source(config, record_name, source_name) for source_name in sources_name}


def _get_record_lines_by_source(config: DocLockConfig, record_name: str, source_name: str) -> Sequence[str]:
    if source_name not in config.sources:
        raise KeyError(f"Could not find source '{source_name}'")
    config_record = config.records[record_name]
    config_source = config.sources[source_name]

    file_path = config_source.path / config_record.path
    if not file_path.is_file():
        raise FileNotFoundError(f"Record '{record_name}' points to non-existent file '{file_path}'")

    return file_path.read_text().splitlines()
