from django.urls import path

from . import views

urlpatterns = [
    path("", views.incident_list, name="incident-list"),
    path("<str:pk>/", views.incident_status, name="incident-status"),
]
