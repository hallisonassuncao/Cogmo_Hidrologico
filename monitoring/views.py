from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .exceptions import DISCLAIMER
from .models import Observation
from .serializers import (
    ErrorResponseSerializer,
    SeriesQuerySerializer,
    SeriesResponseSerializer,
    StationListResponseSerializer,
    StationSerializer,
    SummaryResponseSerializer,
)


def envelope(**payload):
    """Toda resposta da API identifica a amostra como simulada."""
    return {"simulated": True, "disclaimer": DISCLAIMER, **payload}


def station_or_404(station_id):
    station = services.get_station(station_id)
    if station is None:
        raise NotFound(f"Estação '{station_id}' não encontrada.")
    return station


class StationListView(APIView):
    @extend_schema(
        summary="Lista as estações disponíveis",
        responses={200: StationListResponseSerializer},
        tags=["Estações"],
    )
    def get(self, request):
        data = StationSerializer(services.list_stations(), many=True).data
        return Response(envelope(data=data))


class StationSummaryView(APIView):
    @extend_schema(
        summary="Resumo da estação: local e últimas leituras",
        responses={200: SummaryResponseSerializer, 404: ErrorResponseSerializer},
        tags=["Estações"],
    )
    def get(self, request, station_id):
        station = station_or_404(station_id)
        return Response(
            envelope(
                station=StationSerializer(station).data,
                latest=services.get_summary(station),
            )
        )


class StationSeriesView(APIView):
    @extend_schema(
        summary="Série histórica de nível ou chuva",
        parameters=[SeriesQuerySerializer],
        responses={
            200: SeriesResponseSerializer,
            400: ErrorResponseSerializer,
            404: ErrorResponseSerializer,
        },
        tags=["Estações"],
    )
    def get(self, request, station_id):
        station = station_or_404(station_id)
        query = SeriesQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        metric = query.validated_data["metric"]
        hours = query.validated_data["hours"]

        start, end, points = services.get_series(station, metric, hours)
        return Response(
            envelope(
                station_id=station.id,
                metric=metric,
                unit=Observation.UNITS[metric],
                hours=hours,
                start=start,
                end=end,
                count=len(points),
                points=points,
            )
        )


class ApiRootView(APIView):
    @extend_schema(exclude=True)
    def get(self, request):
        base = request.build_absolute_uri("/api/")
        return Response(
            envelope(
                name="API de Monitoramento Hidrológico — COGMO",
                endpoints={
                    "stations": base + "stations",
                    "summary": base + "stations/{id}/summary",
                    "series": base + "stations/{id}/series?metric=level|rain&hours=24",
                },
                docs={
                    "swagger": base + "docs/",
                    "redoc": base + "redoc/",
                    "schema": base + "schema/",
                },
            )
        )
