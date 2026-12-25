from django.db import models

from incidents.domain.choices import Priority, Status
from incidents.domain.workflow import next_status_for

from .querysets import IncidentQuerySet


class Incident(models.Model):
    id = models.CharField(max_length=32, primary_key=True)
    outlet_id = models.CharField(max_length=16)
    title = models.CharField(max_length=255)
    priority = models.CharField(max_length=2, choices=Priority.choices)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = IncidentQuerySet.as_manager()

    class Meta:
        ordering = ["id"]

    @property
    def next_status(self) -> Status | None:
        return next_status_for(current=Status(value=self.status))
