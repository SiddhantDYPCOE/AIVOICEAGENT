
from datetime import date

from app.database.postgres_repository import (
    is_slot_available,
    get_tomorrow_schedule,
    get_waiting_list
)

tomorrow = date(2026, 12, 30)

# T101 already has SLOT_1 assigned to V101.
print(
    "T101 SLOT_1:",
    is_slot_available("T101", tomorrow, "SLOT_1")
)

# T101 does not have SLOT_4 assigned? 
# It does have V104 in SLOT_4.
print(
    "T101 SLOT_4:",
    is_slot_available("T101", tomorrow, "SLOT_4")
)

# T102 does not have SLOT_4 assigned.
print(
    "T102 SLOT_4:",
    is_slot_available("T102", tomorrow, "SLOT_4")
)

print("\nTomorrow's Schedule:")
for appointment in get_tomorrow_schedule(tomorrow):
    print(appointment)

print("\nWaiting List:")
for customer in get_waiting_list():
    print(customer)


from app.database.postgres_repository import find_available_slot

print("\nFirst Available Slot:")
print(find_available_slot(tomorrow))

from app.database.postgres_repository import (
    find_technician_for_requested_slot
)

print("\nRequested SLOT_1:")
print(
    find_technician_for_requested_slot(
        tomorrow,
        "SLOT_1"
    )
)

print("\nRequested SLOT_4:")
print(
    find_technician_for_requested_slot(
        tomorrow,
        "SLOT_4"
    )
)