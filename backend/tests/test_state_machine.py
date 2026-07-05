import pytest

from app.state_machine import (
    InvalidTransitionError,
    can_transition,
    validate_transition,
)

ALL_STATUSES = ["requested", "in_progress", "live", "verified", "failed"]

ALLOWED_TRANSITIONS = [
    ("requested", "in_progress"),
    ("requested", "failed"),
    ("in_progress", "live"),
    ("in_progress", "failed"),
    ("live", "verified"),
    ("live", "failed"),
]

INVALID_TRANSITIONS = [
    (current, new)
    for current in ALL_STATUSES
    for new in ALL_STATUSES
    if (current, new) not in ALLOWED_TRANSITIONS
]


@pytest.mark.parametrize("current, new", ALLOWED_TRANSITIONS)
def test_allowed_transitions_return_true(current, new):
    assert can_transition(current, new) is True


@pytest.mark.parametrize("current, new", INVALID_TRANSITIONS)
def test_all_other_transitions_return_false(current, new):
    assert can_transition(current, new) is False


def test_invalid_transitions_cover_same_status_pairs():
    same_status_pairs = [(s, s) for s in ALL_STATUSES]
    for pair in same_status_pairs:
        assert pair in INVALID_TRANSITIONS


def test_invalid_transitions_cover_terminal_states():
    for terminal in ("verified", "failed"):
        for new in ALL_STATUSES:
            assert (terminal, new) in INVALID_TRANSITIONS


def test_validate_transition_passes_silently_when_allowed():
    validate_transition("requested", "in_progress")


@pytest.mark.parametrize("current, new", INVALID_TRANSITIONS)
def test_validate_transition_raises_with_message(current, new):
    with pytest.raises(InvalidTransitionError) as exc_info:
        validate_transition(current, new)
    message = str(exc_info.value)
    assert current in message
    assert new in message
