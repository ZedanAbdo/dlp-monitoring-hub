from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from app.schemas import AlertEventCreate
from app.services.ingestion.types import ImportSummary


@dataclass(slots=True, frozen=True)
class ConnectorConfigField:
    name: str
    required: bool
    description: str
    example: str = ""


@dataclass(slots=True, frozen=True)
class ConnectorAuthShape:
    mode: str
    description: str
    fields: list[ConnectorConfigField] = field(default_factory=list)


class IngestionConnector(ABC):
    source_system: str
    connector_type: str
    display_name: str

    @abstractmethod
    def load_alerts(self, **kwargs) -> tuple[list[AlertEventCreate], ImportSummary]:
        """Load and normalize alerts for the connector."""

    @property
    def auth_shape(self) -> ConnectorAuthShape | None:
        return None
