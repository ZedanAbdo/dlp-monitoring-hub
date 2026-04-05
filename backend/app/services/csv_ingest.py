from app.services.ingestion.service import parse_csv_content


def parse_alerts_from_csv(source: str, content: bytes):
    alerts, _ = parse_csv_content(source, content)
    return alerts
