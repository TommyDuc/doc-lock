from collections.abc import Mapping, Sequence
from typing import TypeAlias

from pydantic.dataclasses import dataclass
RecordFileKey: TypeAlias = tuple[str, str]


@dataclass(frozen=True, slots=True)
class RecordFile:
    record: str
    source: str
    file_lines: Sequence[str]

    @property
    def key(self) -> RecordFileKey:
        return (self.record, self.source)


