from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, Self

from django.utils import timezone

from incidents.domain.choices import Status
from incidents.domain.exceptions import ConcurrentStatusChange, IncidentNotFound
from incidents.domain.workflow import validate_transition
from incidents.models import Incident
from incidents.models.querysets import OutletScope


class SaveStatus(Protocol):
    def __call__(self, *, incident: Incident, target: Status, changed_at: datetime) -> bool: ...


@dataclass(frozen=True, slots=True)
class ChangeIncidentStatus:
    incident: Incident
    save_if_current: SaveStatus

    @classmethod
    def for_user(cls, user: OutletScope, incident_id: str) -> Self:
        visible = Incident.objects.visible_to(user=user)
        try:
            incident = visible.get(pk=incident_id)
        except Incident.DoesNotExist as exc:
            raise IncidentNotFound from exc
        return cls(incident=incident, save_if_current=visible.update_status_if_current)

    def execute(self, target: Status) -> Incident:
        validate_transition(current=Status(value=self.incident.status), target=target)

        changed_at = timezone.now()
        if not self.save_if_current(incident=self.incident, target=target, changed_at=changed_at):
            raise ConcurrentStatusChange

        self.incident.status = target
        self.incident.updated_at = changed_at
        return self.incident
