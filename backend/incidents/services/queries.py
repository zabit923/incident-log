from collections.abc import Mapping

from incidents.models import Incident
from incidents.models.querysets import IncidentQuerySet, OutletScope


def list_incidents(user: OutletScope, filters: Mapping[str, str]) -> IncidentQuerySet:
    return Incident.objects.visible_to(user=user).filter(**filters)
