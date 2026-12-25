from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Protocol, Self

from django.db import models

if TYPE_CHECKING:
    from incidents.domain.choices import Status

    from .incident import Incident


class OutletScope(Protocol):
    @property
    def outlet_id(self) -> str | None: ...


class IncidentQuerySet(models.QuerySet["Incident"]):
    def visible_to(self, user: OutletScope) -> Self:
        if user.outlet_id is None:
            return self
        return self.filter(outlet_id=user.outlet_id)

    def update_status_if_current(
        self, incident: Incident, target: Status, changed_at: datetime
    ) -> bool:
        current = self.filter(pk=incident.pk, status=incident.status)
        return current.update(status=target, updated_at=changed_at) == 1
