from rest_framework import serializers

from incidents.domain.choices import Priority, Status
from incidents.models import Incident


class IncidentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = (
            "id",
            "outlet_id",
            "title",
            "priority",
            "status",
            "next_status",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class IncidentFilterSerializer(serializers.Serializer):
    outlet_id = serializers.CharField(max_length=16, required=False)
    priority = serializers.ChoiceField(choices=Priority.choices, required=False)
    status = serializers.ChoiceField(choices=Status.choices, required=False)


class StatusChangeSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Status.choices)

    def validate(self, attrs: dict) -> dict[str, Status]:
        if self.initial_data.keys() - self.fields.keys():
            raise serializers.ValidationError("Можно менять только поле status.")
        return {"status": Status(value=attrs["status"])}
