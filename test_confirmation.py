from app.agents.reschedule_confirmation_agent import (
    reschedule_confirmation_agent
)

for response in ["Yes", "Haan", "No", "Nahi", "Maybe later"]:
    result = reschedule_confirmation_agent({
        "reschedule_confirmation_input": response
    })

    print(response, "->", result["reschedule_confirmation"])