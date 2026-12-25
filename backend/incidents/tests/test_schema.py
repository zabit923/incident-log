from rest_framework.test import APISimpleTestCase


class DocumentationTests(APISimpleTestCase):
    def test_documentation_pages_load_without_a_demo_user(self):
        for path, script in [
            ("/api/docs/", "swagger-ui-bundle.js"),
            ("/api/redoc/", "redoc.standalone.js"),
        ]:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertContains(response, "/api/schema/")
                self.assertContains(response, script)
                self.assertContains(response, "/api/static/drf_spectacular_sidecar/")

    def test_schema_describes_authorization_filters_and_status_changes(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, 200)
        schema = response.json()
        auth = schema["components"]["securitySchemes"]["DemoUser"]
        self.assertEqual(
            (auth["type"], auth["in"], auth["name"]), ("apiKey", "header", "X-Demo-User")
        )

        listing = schema["paths"]["/api/incidents/"]["get"]
        update = schema["paths"]["/api/incidents/{id}/"]["patch"]
        for operation in (listing, update):
            self.assertEqual(operation["security"], [{"DemoUser": []}])
        self.assertEqual(
            {param["name"] for param in listing["parameters"] if param["in"] == "query"},
            {"outlet_id", "priority", "status"},
        )
        self.assertTrue(update["requestBody"]["required"])
        self.assertEqual(set(update["responses"]), {"200", "400", "401", "404", "409"})
        models = schema["components"]["schemas"]
        self.assertEqual(models["StatusChange"]["required"], ["status"])
        self.assertEqual(models["TransitionTarget"]["enum"], ["in_progress", "resolved"])
