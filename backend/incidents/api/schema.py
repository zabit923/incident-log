from drf_spectacular.extensions import OpenApiAuthenticationExtension
from drf_spectacular.utils import OpenApiExample, OpenApiParameter, OpenApiResponse, extend_schema

from incidents.domain.choices import Status

from .authentication import DemoAuthentication
from .serializers import IncidentFilterSerializer, IncidentSerializer, StatusChangeSerializer


class DemoAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = DemoAuthentication
    name = "DemoUser"

    def get_security_definition(self, auto_schema) -> dict:
        return {
            "type": "apiKey",
            "in": "header",
            "name": DemoAuthentication.header,
            "description": "Введите `uk` (руководитель УК) или `m01` (менеджер M01).",
        }


unauthorized = OpenApiResponse(description="Тестовый пользователь не указан или неизвестен.")

incident_list_schema = extend_schema(
    tags=["Инциденты"],
    summary="Получить список инцидентов",
    description="Фильтры применяются одновременно и только к доступным пользователю точкам.",
    parameters=[IncidentFilterSerializer],
    responses={
        200: IncidentSerializer(many=True),
        400: OpenApiResponse(description="Некорректное значение фильтра."),
        401: unauthorized,
    },
)

incident_status_schema = extend_schema(
    tags=["Инциденты"],
    summary="Изменить статус инцидента",
    description=(
        "Допустимы только переходы `open → in_progress → resolved`. "
        "Передайте значение `next_status` из списка. Если оно равно `null`, инцидент уже решён."
    ),
    parameters=[
        OpenApiParameter(
            name="id",
            location=OpenApiParameter.PATH,
            description="Идентификатор инцидента",
            examples=[OpenApiExample(name="Инцидент M01", value="I-001")],
        ),
    ],
    request=StatusChangeSerializer,
    examples=[
        OpenApiExample(
            name="Взять в работу", value={"status": Status.IN_PROGRESS}, request_only=True
        ),
        OpenApiExample(name="Завершить", value={"status": Status.RESOLVED}, request_only=True),
    ],
    responses={
        200: IncidentSerializer,
        400: OpenApiResponse(description="Ошибка в теле запроса или недопустимый переход."),
        401: unauthorized,
        404: OpenApiResponse(description="Инцидент отсутствует или недоступен пользователю."),
        409: OpenApiResponse(description="Инцидент изменился во время записи. Обновите список."),
    },
)
