
from datetime import date

from app.database.postgres import SessionLocal
from app.database.models import (
    Customer,
    Technician,
    Visit,
    WaitingListEntry,
    AppointmentSchedule
)


TOMORROW = date(2026, 12, 30)


def seed_database():
    db = SessionLocal()

    try:
        # 1. Create customers
        customers = [
            Customer(id="C101", name="Rahul Sharma", phone="9000000001"),
            Customer(id="C102", name="Priya Patil", phone="9000000002"),
            Customer(id="C103", name="Amit Verma", phone="9000000003"),
            Customer(id="C104", name="Sneha Joshi", phone="9000000004"),
            Customer(id="C105", name="Rohan Mehta", phone="9000000005"),
            Customer(id="C106", name="Neha Kulkarni", phone="9000000006"),
            Customer(id="C107", name="Arjun Singh", phone="9000000007"),
            Customer(id="C108", name="Pooja Desai", phone="9000000008"),
            Customer(id="C109", name="Karan Shah", phone="9000000009"),
            Customer(id="C110", name="Anjali Rao", phone="9000000010"),
            Customer(id="C111", name="Vikas More", phone="9000000011"),
            Customer(id="C112", name="Meera Nair", phone="9000000012"),
            Customer(id="C113", name="Sahil Khan", phone="9000000013"),
            Customer(id="C114", name="Isha Gupta", phone="9000000014"),
        ]

        for customer in customers:
            db.merge(customer)
        db.flush()
        # 2. Create technicians
        technicians = [
            Technician(
                id="T101",
                name="Rajesh Kumar",
                phone="9110000001",
                specialization="Refrigerator"
            ),
            Technician(
                id="T102",
                name="Suresh Patil",
                phone="9110000002",
                specialization="Washing Machine"
            ),
            Technician(
                id="T103",
                name="Amit Jadhav",
                phone="9110000003",
                specialization="AC and Electrical"
            )
        ]

        for technician in technicians:
            db.merge(technician)
        db.flush()
        # 3. Create 10 repair visits
        visit_data = [
            ("V101", "C101", "Refrigerator not cooling"),
            ("V102", "C102", "Washing machine not starting"),
            ("V103", "C103", "AC not cooling"),
            ("V104", "C104", "Refrigerator making noise"),
            ("V105", "C105", "Washing machine leaking water"),
            ("V106", "C106", "AC making unusual noise"),
            ("V107", "C107", "Microwave not heating"),
            ("V108", "C108", "Refrigerator door not closing"),
            ("V109", "C109", "Washing machine vibration"),
            ("V110", "C110", "AC water leakage"),
        ]

        for visit_id, customer_id, problem in visit_data:
            db.merge(
                Visit(
                    id=visit_id,
                    customer_id=customer_id,
                    scheduled_date=TOMORROW,
                    appliance_problem=problem,
                    status="BOOKED"
                )
            )


        
        # 4. Create 4 waiting-list entries
        waiting_data = [
            ("W101", "C111", "Refrigerator repair"),
            ("W102", "C112", "Washing machine repair"),
            ("W103", "C113", "AC repair"),
            ("W104", "C114", "Microwave repair"),
        ]

        for entry_id, customer_id, problem in waiting_data:
            db.merge(
                WaitingListEntry(
                    id=entry_id,
                    customer_id=customer_id,
                    appliance_problem=problem,
                    preferred_date=TOMORROW,
                    status="WAITING",
                    priority=1
                )
            )
        db.flush()
        # 5. Assign the 10 visits to technicians
        # Each technician has four possible slots.
        assignments = [
            ("V101", "T101", "SLOT_1"),
            ("V102", "T101", "SLOT_2"),
            ("V103", "T101", "SLOT_3"),
            ("V104", "T101", "SLOT_4"),

            ("V105", "T102", "SLOT_1"),
            ("V106", "T102", "SLOT_2"),
            ("V107", "T102", "SLOT_3"),

            ("V108", "T103", "SLOT_1"),
            ("V109", "T103", "SLOT_2"),
            ("V110", "T103", "SLOT_3"),
        ]

        for visit_id, technician_id, slot in assignments:
            existing = (
                db.query(AppointmentSchedule)
                .filter_by(visit_id=visit_id)
                .first()
            )

            if existing:
                existing.technician_id = technician_id
                existing.appointment_date = TOMORROW
                existing.slot = slot
                existing.status = "SCHEDULED"
            else:
                db.add(
                    AppointmentSchedule(
                        visit_id=visit_id,
                        technician_id=technician_id,
                        appointment_date=TOMORROW,
                        slot=slot,
                        status="SCHEDULED"
                    )
                )

        db.commit()

        print("Mock database populated successfully!")
        print("Customers:", len(customers))
        print("Technicians:", len(technicians))
        print("Repair visits:", len(visit_data))
        print("Waiting-list entries:", len(waiting_data))
        print("Appointment assignments:", len(assignments))

    except Exception as error:
        db.rollback()
        print("Database seeding failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
