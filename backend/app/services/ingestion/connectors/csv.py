from collections.abc import Callable

from app.schemas import AlertEventCreate
from app.services.ingestion.types import ImportSummary, ParsedRowResult
from app.services.ingestion.utils import read_csv_rows

from .base import IngestionConnector


Parser = Callable[[int, dict[str, str]], ParsedRowResult]


class CsvConnector(IngestionConnector):
    connector_type = "csv"

    def __init__(self, *, source_system: str, display_name: str, parser: Parser) -> None:
        self.source_system = source_system
        self.display_name = display_name
        self._parser = parser

    def load_alerts(self, **kwargs) -> tuple[list[AlertEventCreate], ImportSummary]:
        content = kwargs.get("content")
        if not isinstance(content, bytes):
            raise ValueError("CSV connectors require file content as bytes")

        parsed_alerts: list[AlertEventCreate] = []
        summary = ImportSummary(source_system=self.source_system, file_name="")

        for row_number, row in read_csv_rows(content):
            summary.total_rows += 1
            result = self._parser(row_number, row)
            if result.alert is not None:
                parsed_alerts.append(result.alert)
                continue

            summary.failed += 1
            error_message = result.error or "Unknown parsing error"
            if "identifier" in error_message.lower():
                summary.skipped_missing_id += 1
            summary.errors.append(f"Row {row_number}: {error_message}")

        return parsed_alerts, summary
