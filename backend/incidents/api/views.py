from django.views.decorators.cache import never_cache
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

from incidents.services.commands import ChangeIncidentStatus
from incidents.services.queries import list_incidents

from .schema import incident_list_schema, incident_status_schema
from .serializers import IncidentFilterSerializer, IncidentSerializer, StatusChangeSerializer


@never_cache
@incident_list_schema
@api_view(["GET"])
def incident_list(request: Request) -> Response:
    filters = IncidentFilterSerializer(data=request.query_params)
    filters.is_valid(raise_exception=True)
    incidents = list_incidents(user=request.user, filters=filters.validated_data)
    return Response(data=IncidentSerializer(instance=incidents, many=True).data)


@incident_status_schema
@api_view(["PATCH"])
def incident_status(request: Request, pk: str) -> Response:
    command = ChangeIncidentStatus.for_user(user=request.user, incident_id=pk)
    payload = StatusChangeSerializer(data=request.data)
    payload.is_valid(raise_exception=True)
    updated = command.execute(target=payload.validated_data["status"])
    return Response(data=IncidentSerializer(instance=updated).data)
