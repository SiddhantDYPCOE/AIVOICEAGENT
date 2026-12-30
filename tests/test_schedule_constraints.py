from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.database.models import AppointmentSchedule, Base


@pytest.fixture
def database_session():
    # Use an isolated in-memory database so this test never changes real data.
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine)

    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def test_database_rejects_duplicate_technician_slot(database_session):
    first_appointment = AppointmentSchedule(
        visit_id="V_TEST_1",
        technician_id="T_TEST_1",
        appointment_date=date(2026, 12, 31),
        slot="SLOT_1",
        status="SCHEDULED",
    )
    database_session.add(first_appointment)
    database_session.commit()

    duplicate_appointment = AppointmentSchedule(
        visit_id="V_TEST_2",
        technician_id="T_TEST_1",
        appointment_date=date(2026, 12, 31),
        slot="SLOT_1",
        status="SCHEDULED",
    )
    database_session.add(duplicate_appointment)

    with pytest.raises(IntegrityError):
        database_session.commit()

    database_session.rollback()

    saved_appointments = (
        database_session.query(AppointmentSchedule)
        .filter_by(
            technician_id="T_TEST_1",
            appointment_date=date(2026, 12, 31),
            slot="SLOT_1",
            status="SCHEDULED",
        )
        .all()
    )

    assert len(saved_appointments) == 1
    assert saved_appointments[0].visit_id == "V_TEST_1"
