from rest_framework import serializers

from .models import Observation, Station
from .services import MAX_HOURS, MIN_HOURS


class StationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Station
        fields = ["id", "name", "river", "municipality"]


class SeriesQuerySerializer(serializers.Serializer):
    """Validação dos parâmetros de query de /series."""

    metric = serializers.ChoiceField(
        choices=[m.value for m in Observation.Metric],
        help_text="Métrica: `level` (nível, m) ou `rain` (chuva, mm/h).",
    )
    hours = serializers.IntegerField(
        min_value=MIN_HOURS, max_value=MAX_HOURS, default=24,
        help_text=f"Janela em horas ({MIN_HOURS} a {MAX_HOURS}). Padrão: 24.",
    )


# ---- Serializers de resposta (usados na documentação OpenAPI e na montagem das respostas) ----

class EnvelopeSerializer(serializers.Serializer):
    simulated = serializers.BooleanField(help_text="Sempre true: dados sintéticos.")
    disclaimer = serializers.CharField()


class StationListResponseSerializer(EnvelopeSerializer):
    data = StationSerializer(many=True)


class ReadingSerializer(serializers.Serializer):
    value = serializers.FloatField()
    unit = serializers.CharField()
    observed_at = serializers.DateTimeField(help_text="ISO 8601, UTC.")


class SummaryLatestSerializer(serializers.Serializer):
    level = ReadingSerializer(allow_null=True)
    rain = ReadingSerializer(allow_null=True)


class SummaryResponseSerializer(EnvelopeSerializer):
    station = StationSerializer()
    latest = SummaryLatestSerializer()


class SeriesPointSerializer(serializers.Serializer):
    observed_at = serializers.DateTimeField(help_text="ISO 8601, UTC.")
    value = serializers.FloatField()


class SeriesResponseSerializer(EnvelopeSerializer):
    station_id = serializers.CharField()
    metric = serializers.ChoiceField(choices=["level", "rain"])
    unit = serializers.CharField()
    hours = serializers.IntegerField()
    start = serializers.DateTimeField()
    end = serializers.DateTimeField()
    count = serializers.IntegerField()
    points = SeriesPointSerializer(many=True)


class ErrorBodySerializer(serializers.Serializer):
    status = serializers.IntegerField()
    code = serializers.CharField()
    message = serializers.CharField()
    details = serializers.JSONField(allow_null=True)


class ErrorResponseSerializer(EnvelopeSerializer):
    error = ErrorBodySerializer()
