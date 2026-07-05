ALLOWED_TRANSITIONS = {
    "requested": {"in_progress", "failed"},
    "in_progress": {"live", "failed"},
    "live": {"verified", "failed"},
    "verified": set(),
    "failed": set(),
}


class InvalidTransitionError(Exception):
    pass


def can_transition(current: str, new: str) -> bool:
    return new in ALLOWED_TRANSITIONS.get(current, set())


def validate_transition(current: str, new: str) -> None:
    if not can_transition(current, new):
        raise InvalidTransitionError(
            f"Cannot transition from '{current}' to '{new}'"
        )
