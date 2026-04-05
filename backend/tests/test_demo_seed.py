from app.db import Base
from app.models import AlertCaseLink, AlertEvent, AlertEventStatus, Case, RiskLevel
from app.seed_data import seed_database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def build_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    return testing_session()


def test_demo_seed_populates_realistic_data() -> None:
    session = build_session()
    try:
        seed_database(session)

        assert session.query(AlertEvent).count() >= 40
        assert session.query(Case).count() >= 3
        assert session.query(AlertCaseLink).count() >= 3
        assert session.query(AlertEvent).filter(AlertEvent.risk_level == RiskLevel.critical).count() >= 1
        assert session.query(AlertEvent).filter(AlertEvent.status == AlertEventStatus.false_positive).count() >= 1
    finally:
        session.close()
