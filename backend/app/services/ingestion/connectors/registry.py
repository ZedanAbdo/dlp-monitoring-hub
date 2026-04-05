from app.services.ingestion.parsers.purview import parse_purview_csv
from app.services.ingestion.parsers.strac import parse_strac_csv
from app.services.ingestion.parsers.trustifi import parse_trustifi_csv

from .api_placeholders import (
    build_purview_api_connector,
    build_strac_api_connector,
    build_trustifi_api_connector,
)
from .base import IngestionConnector
from .csv import CsvConnector


CONNECTORS: dict[tuple[str, str], IngestionConnector] = {
    ("strac", "csv"): CsvConnector(source_system="strac", display_name="Strac CSV", parser=parse_strac_csv),
    ("purview", "csv"): CsvConnector(source_system="purview", display_name="Purview CSV", parser=parse_purview_csv),
    ("trustifi", "csv"): CsvConnector(source_system="trustifi", display_name="Trustifi CSV", parser=parse_trustifi_csv),
    ("strac", "api"): build_strac_api_connector(),
    ("purview", "api"): build_purview_api_connector(),
    ("trustifi", "api"): build_trustifi_api_connector(),
}


def get_connector(source_system: str, connector_type: str = "csv") -> IngestionConnector:
    source_key = source_system.strip().lower()
    connector_key = connector_type.strip().lower()
    connector = CONNECTORS.get((source_key, connector_key))
    if connector is None:
        raise ValueError(f"Unsupported connector '{connector_type}' for source '{source_system}'")
    return connector


def list_connectors() -> list[IngestionConnector]:
    return list(CONNECTORS.values())
