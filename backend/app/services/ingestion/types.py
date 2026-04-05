from dataclasses import dataclass, field

from app.schemas import AlertEventCreate


@dataclass(slots=True)
class ParsedRowResult:
    row_number: int
    alert: AlertEventCreate | None = None
    error: str | None = None


@dataclass(slots=True)
class ImportSummary:
    source_system: str
    file_name: str
    total_rows: int = 0
    imported: int = 0
    skipped: int = 0
    failed: int = 0
    skipped_duplicates: int = 0
    skipped_missing_id: int = 0
    errors: list[str] = field(default_factory=list)
