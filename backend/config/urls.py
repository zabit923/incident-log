from django.urls import include, path

urlpatterns = [
    path("api/incidents/", include("incidents.api.urls")),
]
