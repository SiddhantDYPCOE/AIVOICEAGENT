
from datetime import date

from sqlalchemy.exc import IntegrityError

from app.database.postgres import SessionLocal
from app.database.models import (
    Customer,
    Technician,
    Visit,
    WaitingListEntry,
    AppointmentSchedule
)


def is_slot_available(
    technician_id: str,
    appointment_date: date,
    slot: str
) -> bool:

    db = SessionLocal()

    try:
        existing = (
            db.query(AppointmentSchedule)
            .filter_by(
                technician_id=technician_id,
                appointment_date=appointment_date,
                slot=slot,
                status="SCHEDULED"
            )
            .first()
        )

        return existing is None

    finally:
        db.close()


def assign_appointment(
    visit_id: str,
    technician_id: str,
    appointment_date: date,
    slot: str
) -> bool:

    db = SessionLocal()

    try:
        if not is_slot_available(
            technician_id,
            appointment_date,
            slot
        ):
            return False

        appointment = AppointmentSchedule(
            visit_id=visit_id,
            technician_id=technician_id,
            appointment_date=appointment_date,
            slot=slot,
            status="SCHEDULED"
        )

        db.add(appointment)
        db.commit()

        return True

    except IntegrityError:
        db.rollback()
        return False

    finally:
        db.close()

def reschedule_appointment(
    visit_id: str,
    technician_id: str,
    appointment_date: date,
    slot: str
) -> bool:

    db = SessionLocal()

    try:
        appointment = (
            db.query(AppointmentSchedule)
            .filter_by(visit_id=visit_id)
            .with_for_update()
            .first()
        )

        if not appointment:
            return False

        existing = (
            db.query(AppointmentSchedule)
            .filter(
                AppointmentSchedule.technician_id == technician_id,
                AppointmentSchedule.appointment_date == appointment_date,
                AppointmentSchedule.slot == slot,
                AppointmentSchedule.status == "SCHEDULED",
                AppointmentSchedule.visit_id != visit_id
            )
            .first()
        )

        if existing:
            return False

        appointment.technician_id = technician_id
        appointment.appointment_date = appointment_date
        appointment.slot = slot
        appointment.status = "SCHEDULED"

        visit = db.query(Visit).filter_by(id=visit_id).first()

        if visit:
            visit.scheduled_date = appointment_date
            visit.preferred_time = slot

        db.commit()

        return True

    except IntegrityError:
        db.rollback()
        return False

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def get_tomorrow_schedule(appointment_date: date) -> list:

    db = SessionLocal()

    try:
        results = (
            db.query(
                AppointmentSchedule,
                Technician.name,
                Visit.appliance_problem,
                Customer.name
            )
            .join(
                Technician,
                AppointmentSchedule.technician_id == Technician.id
            )
            .join(
                Visit,
                AppointmentSchedule.visit_id == Visit.id
            )
            .join(
                Customer,
                Visit.customer_id == Customer.id
            )
            .filter(
                AppointmentSchedule.appointment_date == appointment_date,
                AppointmentSchedule.status == "SCHEDULED"
            )
            .order_by(
                Technician.id,
                AppointmentSchedule.slot
            )
            .all()
        )

        schedule = []

        for appointment, technician_name, problem, customer_name in results:
            schedule.append({
                "visit_id": appointment.visit_id,
                "customer_name": customer_name,
                "technician_id": appointment.technician_id,
                "technician_name": technician_name,
                "slot": appointment.slot,
                "appliance_problem": problem,
                "status": appointment.status
            })

        return schedule

    finally:
        db.close()


def get_waiting_list() -> list:

    db = SessionLocal()

    try:
        results = (
            db.query(WaitingListEntry, Customer.name)
            .join(
                Customer,
                WaitingListEntry.customer_id == Customer.id
            )
            .filter(WaitingListEntry.status == "WAITING")
            .order_by(WaitingListEntry.priority.desc())
            .all()
        )

        return [
            {
                "waiting_id": entry.id,
                "customer_id": entry.customer_id,
                "customer_name": customer_name,
                "appliance_problem": entry.appliance_problem,
                "preferred_date": entry.preferred_date,
                "preferred_time": entry.preferred_time,
                "priority": entry.priority
            }
            for entry, customer_name in results
        ]

    finally:
        db.close()


def find_available_slot(appointment_date: date) -> dict | None:

    db = SessionLocal()

    try:
        technicians = (
            db.query(Technician)
            .filter(Technician.is_active == True)
            .order_by(Technician.id)
            .all()
        )

        slots = [
            "SLOT_1",
            "SLOT_2",
            "SLOT_3",
            "SLOT_4"
        ]

        for technician in technicians:
            for slot in slots:

                existing = (
                    db.query(AppointmentSchedule)
                    .filter_by(
                        technician_id=technician.id,
                        appointment_date=appointment_date,
                        slot=slot,
                        status="SCHEDULED"
                    )
                    .first()
                )

                if existing is None:
                    return {
                        "technician_id": technician.id,
                        "technician_name": technician.name,
                        "slot": slot
                    }

        return None

    finally:
        db.close()


def find_technician_for_requested_slot(
    appointment_date: date,
    requested_slot: str
) -> dict | None:

    db = SessionLocal()

    try:
        technicians = (
            db.query(Technician)
            .filter(Technician.is_active == True)
            .order_by(Technician.id)
            .all()
        )

        for technician in technicians:

            existing = (
                db.query(AppointmentSchedule)
                .filter_by(
                    technician_id=technician.id,
                    appointment_date=appointment_date,
                    slot=requested_slot,
                    status="SCHEDULED"
                )
                .first()
            )

            if existing is None:
                return {
                    "technician_id": technician.id,
                    "technician_name": technician.name,
                    "slot": requested_slot
                }

        return None

    finally:
        db.close()


def assign_waiting_customer_to_slot(
    technician_id: str,
    appointment_date: date,
    slot: str
) -> dict | None:

    db = SessionLocal()

    try:
        existing = (
            db.query(AppointmentSchedule)
            .filter_by(
                technician_id=technician_id,
                appointment_date=appointment_date,
                slot=slot
            )
            .with_for_update()
            .first()
        )

        if existing:
            return None

        waiting_entry = (
            db.query(WaitingListEntry)
            .filter(
                WaitingListEntry.status == "WAITING",
                WaitingListEntry.preferred_date == appointment_date
            )
            .order_by(WaitingListEntry.priority.desc())
            .with_for_update(skip_locked=True)
            .first()
        )

        if not waiting_entry:
            return None

        
        visit_id = f"WAIT-{waiting_entry.id}"

        existing_visit = (
            db.query(Visit)
            .filter_by(id=visit_id)
            .first()
        )

        if existing_visit:
            return None

        visit = Visit(
            id=visit_id,
            customer_id=waiting_entry.customer_id,
            scheduled_date=appointment_date,
            appliance_problem=waiting_entry.appliance_problem,
            preferred_time=slot,
            status="BOOKED"
        )

        db.add(visit)
        db.flush()

        appointment = AppointmentSchedule(
            visit_id=visit_id,
            technician_id=technician_id,
            appointment_date=appointment_date,
            slot=slot,
            status="SCHEDULED"
        )

        db.add(appointment)

        waiting_entry.status = "SCHEDULED"

        db.commit()

        return {
            "waiting_id": waiting_entry.id,
            "customer_id": waiting_entry.customer_id,
            "visit_id": visit_id,
            "technician_id": technician_id,
            "appointment_date": appointment_date,
            "slot": slot,
            "status": "SCHEDULED"
        }

    except IntegrityError:
        db.rollback()
        return None

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_visit_appointment(visit_id: str) -> dict | None:
    db = SessionLocal()

    try:
        appointment = (
            db.query(AppointmentSchedule)
            .filter_by(
                visit_id=visit_id,
                status="SCHEDULED"
            )
            .first()
        )

        if not appointment:
            return None

        return {
            "technician_id": appointment.technician_id,
            "appointment_date": appointment.appointment_date,
            "slot": appointment.slot
        }

    finally:
        db.close()
