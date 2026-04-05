from app.schemas import AlertEventCreate
from app.services.ingestion.types import ImportSummary

from .base import ConnectorAuthShape, ConnectorConfigField, IngestionConnector


class ApiPlaceholderConnector(IngestionConnector):
    connector_type = "api"

    def __init__(
        self,
        *,
        source_system: str,
        display_name: str,
        auth_shape: ConnectorAuthShape,
        config_notes: str,
    ) -> None:
        self.source_system = source_system
        self.display_name = display_name
        self._auth_shape = auth_shape
        self.config_notes = config_notes

    @property
    def auth_shape(self) -> ConnectorAuthShape | None:
        return self._auth_shape

    def load_alerts(self, **kwargs) -> tuple[list[AlertEventCreate], ImportSummary]:
        raise NotImplementedError(
            f"{self.display_name} API connector is a documented placeholder only. "
            f"Expected auth mode: {self._auth_shape.mode}. {self.config_notes}"
        )


def build_strac_api_connector() -> ApiPlaceholderConnector:
    return ApiPlaceholderConnector(
        source_system="strac",
        display_name="Strac API",
        auth_shape=ConnectorAuthShape(
            mode="bearer_token",
            description="Use a Strac service account token scoped to alert read access.",
            fields=[
                ConnectorConfigField("base_url", True, "Strac API base URL", "https://tenant.strac.example/api"),
                ConnectorConfigField("api_token", True, "Bearer token for alert read access", "strac-demo-token"),
                ConnectorConfigField("workspace_id", False, "Optional workspace or tenant identifier", "workspace-123"),
            ],
        ),
        config_notes="Plan for paginated alert fetches plus a cursor or last-seen timestamp checkpoint.",
    )


def build_purview_api_connector() -> ApiPlaceholderConnector:
    return ApiPlaceholderConnector(
        source_system="purview",
        display_name="Purview API",
        auth_shape=ConnectorAuthShape(
            mode="azure_ad_client_credentials",
            description="Use an Azure AD app registration with permissions to read Purview DLP alerts.",
            fields=[
                ConnectorConfigField("tenant_id", True, "Azure tenant identifier", "00000000-0000-0000-0000-000000000000"),
                ConnectorConfigField("client_id", True, "Azure application client ID", "11111111-1111-1111-1111-111111111111"),
                ConnectorConfigField("client_secret", True, "Azure application secret", "demo-secret"),
                ConnectorConfigField("base_url", False, "Optional Microsoft endpoint override", "https://graph.microsoft.com"),
            ],
        ),
        config_notes="Plan for token acquisition, throttling-aware pagination, and an explicit alert time window.",
    )


def build_trustifi_api_connector() -> ApiPlaceholderConnector:
    return ApiPlaceholderConnector(
        source_system="trustifi",
        display_name="Trustifi API",
        auth_shape=ConnectorAuthShape(
            mode="api_key",
            description="Use a Trustifi API key or service token scoped to outbound security event reads.",
            fields=[
                ConnectorConfigField("base_url", True, "Trustifi API base URL", "https://api.trustifi.example"),
                ConnectorConfigField("api_key", True, "Trustifi API key", "trustifi-demo-key"),
                ConnectorConfigField("account_id", False, "Optional tenant or account identifier", "account-456"),
            ],
        ),
        config_notes="Plan for incremental polling and mapping Trustifi event payloads into normalized alert records.",
    )
