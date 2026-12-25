from unittest.mock import Mock

from django.test import TestCase

from incidents.api.authentication import DemoUser
from incidents.domain.choices import Priority, Status
from incidents.domain.exceptions import ConcurrentStatusChange, IncidentNotFound, InvalidTransition
from incidents.models import Incident
from incidents.services.commands import ChangeIncidentStatus
from incidents.services.queries import list_incidents


class IncidentServiceTests(TestCase):
    def setUp(self):
        self.incident = Incident.objects.create(
            id="I-100", outlet_id="M01", title="Тест", priority=Priority.S1
        )
        self.foreign = Incident.objects.create(
            id="I-101", outlet_id="M02", title="Другая точка", priority=Priority.S2
        )
        self.manager = DemoUser(username="m01", outlet_id="M01")

    def test_outlet_filter_cannot_expand_access(self):
        incidents = list_incidents(user=self.manager, filters={"outlet_id": self.foreign.outlet_id})
        self.assertFalse(incidents.exists())

    def test_foreign_incident_cannot_be_loaded_for_update(self):
        with self.assertRaises(IncidentNotFound):
            ChangeIncidentStatus.for_user(user=self.manager, incident_id=self.foreign.pk)

    def test_invalid_transition_does_not_call_storage(self):
        save = Mock()
        command = ChangeIncidentStatus(incident=self.incident, save_if_current=save)
        with self.assertRaises(InvalidTransition):
            command.execute(target=Status.RESOLVED)
        save.assert_not_called()

    def test_stale_copy_cannot_overwrite_a_newer_status(self):
        stale = ChangeIncidentStatus.for_user(user=self.manager, incident_id=self.incident.pk)
        original_time = stale.incident.updated_at
        current = ChangeIncidentStatus.for_user(user=self.manager, incident_id=self.incident.pk)
        current.execute(target=Status.IN_PROGRESS)
        resolved_at = current.execute(target=Status.RESOLVED).updated_at

        with self.assertRaises(ConcurrentStatusChange):
            stale.execute(target=Status.IN_PROGRESS)

        self.assertEqual(stale.incident.status, Status.OPEN)
        self.assertEqual(stale.incident.updated_at, original_time)
        self.incident.refresh_from_db()
        self.assertEqual(self.incident.status, Status.RESOLVED)
        self.assertEqual(self.incident.updated_at, resolved_at)

    def test_access_is_rechecked_if_outlet_changes_before_write(self):
        command = ChangeIncidentStatus.for_user(user=self.manager, incident_id=self.incident.pk)
        Incident.objects.filter(pk=self.incident.pk).update(outlet_id="M02")

        with self.assertRaises(ConcurrentStatusChange):
            command.execute(target=Status.IN_PROGRESS)

        self.incident.refresh_from_db()
        self.assertEqual(self.incident.outlet_id, "M02")
        self.assertEqual(self.incident.status, Status.OPEN)
