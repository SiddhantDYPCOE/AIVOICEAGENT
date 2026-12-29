
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    Date,
    DateTime,
    Text,
    ForeignKey,
    UniqueConstraint,
    Index
)

from app.database.postgres import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(String(20), primary_key=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False, unique=True)
    do_not_call = Column(Boolean, default=False, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class Technician(Base):
    __tablename__ = "technicians"

    id = Column(String(20), primary_key=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20))
    specialization = Column(String(100))
    is_active = Column(Boolean, default=True, nullable=False)


class Visit(Base):
    __tablename__ = "visits"

    id = Column(String(20), primary_key=True)

    customer_id = Column(
        String(20),
        ForeignKey("customers.id"),
        nullable=False
    )

    scheduled_date = Column(Date, nullable=False)
    appliance_problem = Column(Text)

    landmark = Column(String(255))
    preferred_time = Column(String(50))

    status = Column(
        String(30),
        default="BOOKED",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class WaitingListEntry(Base):
    __tablename__ = "waiting_list"

    id = Column(String(20), primary_key=True)

    customer_id = Column(
        String(20),
        ForeignKey("customers.id"),
        nullable=False
    )

    appliance_problem = Column(Text)
    preferred_date = Column(Date)
    preferred_time = Column(String(50))

    status = Column(
        String(30),
        default="WAITING",
        nullable=False
    )

    priority = Column(Integer, default=1, nullable=False)


class CallResponse(Base):
    __tablename__ = "call_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)

    customer_id = Column(
        String(20),
        ForeignKey("customers.id"),
        nullable=False
    )

    visit_id = Column(
        String(20),
        ForeignKey("visits.id"),
        nullable=False
    )

    customer_input = Column(Text)
    call_status = Column(String(30), nullable=False)
    intent = Column(String(30))

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class AppointmentSchedule(Base):
    __tablename__ = "appointment_schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)

    visit_id = Column(
        String(20),
        ForeignKey("visits.id"),
        nullable=False,
        unique=True
    )

    technician_id = Column(
        String(20),
        ForeignKey("technicians.id"),
        nullable=False
    )

    appointment_date = Column(Date, nullable=False)

    # Example: MORNING, AFTERNOON, EVENING
    slot = Column(String(30), nullable=False)

    status = Column(
        String(30),
        default="SCHEDULED",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        UniqueConstraint(
            "technician_id",
            "appointment_date",
            "slot",
            name="uq_technician_date_slot"
        ),
        Index(
            "idx_schedule_date_technician",
            "appointment_date",
            "technician_id"
        )
    )
