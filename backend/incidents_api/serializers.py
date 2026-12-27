from rest_framework import serializers

from .services import get_model


class PredictSerializer(serializers.Serializer):
    """One required number >= 0 per incident type; the fields come from the saved model."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in get_model()["col_names"]:
            self.fields[name] = serializers.FloatField(min_value=0, required=True)

    def to_internal_value(self, data):
        if isinstance(data, dict):
            unknown = [key for key in data if key not in self.fields]
            if unknown:
                raise serializers.ValidationError(
                    {"unknown_fields": f"Unknown incident type(s): {unknown}. "
                                       f"Expected: {list(self.fields)}."}
                )
            booleans = {key: "Must be a number, not true/false."
                        for key, value in data.items() if isinstance(value, bool)}
            if booleans:
                raise serializers.ValidationError(booleans)
        return super().to_internal_value(data)
