from .choices import Status
from .exceptions import InvalidTransition

_NEXT_STATUS: dict[Status, Status | None] = {
    Status.OPEN: Status.IN_PROGRESS,
    Status.IN_PROGRESS: Status.RESOLVED,
    Status.RESOLVED: None,
}
TRANSITION_TARGETS = [status for status in _NEXT_STATUS.values() if status is not None]


def next_status_for(current: Status) -> Status | None:
    return _NEXT_STATUS[current]


def validate_transition(current: Status, target: Status) -> None:
    allowed = next_status_for(current=current)
    if allowed is None or target != allowed:
        raise InvalidTransition(current=current, target=target, allowed=allowed)
