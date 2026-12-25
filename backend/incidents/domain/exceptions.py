from .choices import Status


class IncidentNotFound(LookupError):
    pass


class ConcurrentStatusChange(Exception):
    pass


class InvalidTransition(ValueError):
    def __init__(
        self,
        current: Status,
        target: Status,
        allowed: Status | None,
    ) -> None:
        super().__init__(f"{current} → {target}")
        self.current = current
        self.target = target
        self.allowed = allowed
