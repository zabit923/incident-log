from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from rest_framework.test import APITestCase

from incidents.models import Incident
from incidents.models.querysets import IncidentQuerySet


class IncidentAPITests(APITestCase):
    url = "/api/incidents/"

    @classmethod
    def setUpTestData(cls):
        call_command("seed_incidents", stdout=StringIO())

    def setUp(self):
        self.client.credentials(HTTP_X_DEMO_USER="uk")

    def list_ids(self, **filters):
        response = self.client.get(self.url, filters)
        self.assertEqual(response.status_code, 200)
        return [row["id"] for row in response.json()]

    def patch_incident(self, pk, **data):
        return self.client.patch(f"{self.url}{pk}/", data, format="json")

    def test_missing_and_unknown_users_are_rejected(self):
        for headers in ({}, {"HTTP_X_DEMO_USER": "admin"}):
            with self.subTest(headers=headers):
                self.client.credentials(**headers)
                self.assertEqual(self.client.get(self.url).status_code, 401)
                self.assertEqual(
                    self.patch_incident(pk="I-001", status="in_progress").status_code, 401
                )

    def test_user_scope_applies_before_filters(self):
        self.assertEqual(self.list_ids(), ["I-001", "I-002", "I-003"])
        self.client.credentials(HTTP_X_DEMO_USER="m01")
        self.assertEqual(self.list_ids(), ["I-001", "I-003"])
        self.assertEqual(self.list_ids(outlet_id="M02"), [])

    def test_manager_cannot_modify_another_outlet(self):
        self.client.credentials(HTTP_X_DEMO_USER="m01")
        foreign = self.patch_incident(pk="I-002", status="resolved")
        missing = self.patch_incident(pk="I-999", status="resolved")
        self.assertEqual(foreign.status_code, 404)
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(foreign.json(), missing.json())
        self.assertEqual(Incident.objects.get(pk="I-002").status, "in_progress")

    def test_access_is_checked_before_parsing_the_patch_body(self):
        self.client.credentials(HTTP_X_DEMO_USER="m01")
        for pk, expected in [("I-002", 404), ("I-999", 404), ("I-001", 400)]:
            with self.subTest(pk=pk):
                response = self.client.patch(
                    f"{self.url}{pk}/", data="{", content_type="application/json"
                )
                self.assertEqual(response.status_code, expected)

    def test_status_conflict_returns_a_refresh_hint(self):
        with patch.object(IncidentQuerySet, "update_status_if_current", return_value=False):
            response = self.patch_incident(pk="I-001", status="in_progress")
        self.assertEqual(response.status_code, 409)
        self.assertIn("Обновите список", response.json()["detail"])

    def test_filters_can_be_combined(self):
        self.assertEqual(self.list_ids(outlet_id="M01"), ["I-001", "I-003"])
        self.assertEqual(self.list_ids(priority="S2"), ["I-002"])
        self.assertEqual(self.list_ids(status="resolved"), ["I-003"])
        self.assertEqual(self.list_ids(outlet_id="M01", status="open", priority="S1"), ["I-001"])
        self.assertEqual(self.list_ids(outlet_id="M01", priority="S2"), [])
        self.assertEqual(self.client.get(self.url, {"status": "typo"}).status_code, 400)

    def test_skip_is_rejected_without_writing(self):
        incident = Incident.objects.get(pk="I-001")
        previous_time = incident.updated_at
        response = self.patch_incident(pk=incident.pk, status="resolved")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["status"],
            ["Из статуса «Открыт» можно перейти только в «В работе» (in_progress)."],
        )
        incident.refresh_from_db()
        self.assertEqual(incident.status, "open")
        self.assertEqual(incident.updated_at, previous_time)

    def test_resolved_incident_has_no_next_step(self):
        response = self.patch_incident(pk="I-003", status="open")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"status": ["Инцидент уже решён."]})

    def test_manager_can_progress_own_incident_in_order(self):
        self.client.credentials(HTTP_X_DEMO_USER="m01")
        incident = Incident.objects.get(pk="I-001")
        created_at, updated_at = incident.created_at, incident.updated_at
        for target, following in [("in_progress", "resolved"), ("resolved", None)]:
            response = self.patch_incident(pk=incident.pk, status=target)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["status"], target)
            self.assertEqual(response.json()["next_status"], following)
            incident.refresh_from_db()
            self.assertEqual(incident.status, target)
            self.assertEqual(incident.created_at, created_at)
            self.assertGreater(incident.updated_at, updated_at)
            updated_at = incident.updated_at

    def test_backwards_repeated_and_terminal_transitions_fail(self):
        for pk, target in [
            ("I-001", "open"),
            ("I-002", "open"),
            ("I-002", "in_progress"),
            ("I-003", "in_progress"),
            ("I-003", "open"),
            ("I-003", "resolved"),
        ]:
            with self.subTest(pk=pk, target=target):
                self.assertEqual(self.patch_incident(pk=pk, status=target).status_code, 400)

    def test_only_status_can_be_changed(self):
        for data in [{}, {"status": "unknown"}, {"status": "in_progress", "outlet_id": "M02"}]:
            with self.subTest(data=data):
                self.assertEqual(self.patch_incident(pk="I-001", **data).status_code, 400)
        self.assertEqual(self.list_ids(status="open", outlet_id="M01"), ["I-001"])

    def test_normal_seed_preserves_changes_and_reset_restores_fixture(self):
        self.assertEqual(self.patch_incident(pk="I-002", status="resolved").status_code, 200)
        call_command("seed_incidents", stdout=StringIO())
        self.assertEqual(self.list_ids(status="resolved"), ["I-002", "I-003"])
        call_command("seed_incidents", "--reset", stdout=StringIO())
        self.assertEqual(self.list_ids(status="resolved"), ["I-003"])
