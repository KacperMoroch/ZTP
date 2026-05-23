class OrderStatus:
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

ALLOWED_STATUS_TRANSITIONS = {
    OrderStatus.PENDING: {
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
    },
    OrderStatus.COMPLETED: set(),
    OrderStatus.CANCELLED: set(),
}

class StateTransitionError(Exception):
    pass

def validate_status_transition(current_status: str, new_status: str) -> None:
    if new_status not in ALLOWED_STATUS_TRANSITIONS.get(current_status, set()):
        raise StateTransitionError(f"Niedozwolone przejście statusu z {current_status} na {new_status}")