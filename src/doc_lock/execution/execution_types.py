from collections.abc import Mapping, Sequence
from typing import TypeAlias

from pydantic.dataclasses import dataclass
RecordFileKey: TypeAlias = tuple[str, str]


@dataclass(frozen=True, slots=True)
class RecordFile:
    record_name: str
    source_name: str
    file_lines: Sequence[str]

    @property
    def key(self) -> RecordFileKey:
        return (self.record_name, self.source_name)


