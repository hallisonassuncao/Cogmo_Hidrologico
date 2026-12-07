"""Regras de negócio e acesso a dados (camada de serviço)."""
import csv
from datetime import datetime, timedelta, timezone as dt_timezone
from pathlib import Path

from django.db import transaction
from django.utils import timezone

from .models import Observation, Station

MIN_HOURS, MAX_HOURS = 1, 72


def list_stations():
    return Station.objects.order_by("id")


def get_station(station_id):
    return Station.objects.filter(pk=station_id).first()


def get_series(station, metric, hours):
    """Pontos da janela [agora - hours, agora], ordenados por horário (crescente).

    Lacunas não são preenchidas: se não há leitura, o ponto simplesmente não existe.
    """
    end = timezone.now()
    start = end - timedelta(hours=hours)
    points = list(
        Observation.objects.filter(
            station=station, metric=metric, observed_at__gte=start, observed_at__lte=end
        )
        .order_by("observed_at")
        .values("observed_at", "value")
    )
    return start, end, points


def get_latest(station, metric):
    return (
        Observation.objects.filter(station=station, metric=metric)
        .order_by("-observed_at")
        .values("value", "unit", "observed_at")
        .first()
    )


def get_summary(station):
    return {m.value: get_latest(station, m.value) for m in Observation.Metric}


# ---------- Carga de CSV (ETL do seed) ----------

def _parse_utc(text):
    dt = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=dt_timezone.utc)


@transaction.atomic
def load_stations_csv(path):
    created = 0
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            _, was_created = Station.objects.update_or_create(
                id=row["id"].strip(),
                defaults={
                    "name": row["name"].strip(),
                    "river": row["river"].strip(),
                    "municipality": row["municipality"].strip(),
                },
            )
            created += was_created
    return created


@transaction.atomic
def load_observations_csv(path, batch_size=1000):
    """Carrega observations.csv ignorando linhas já existentes (idempotente)."""
    valid_metrics = {m.value for m in Observation.Metric}
    before = Observation.objects.count()
    batch, read = [], 0

    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["metric"] not in valid_metrics:
                raise ValueError(f"Métrica inválida no CSV: {row['metric']!r}")
            batch.append(
                Observation(
                    station_id=row["station_id"].strip(),
                    metric=row["metric"],
                    observed_at=_parse_utc(row["observed_at"]),
                    value=float(row["value"]),
                    unit=row["unit"],
                    source=row.get("source") or "synthetic",
                )
            )
            read += 1
            if len(batch) >= batch_size:
                Observation.objects.bulk_create(batch, ignore_conflicts=True)
                batch = []
        if batch:
            Observation.objects.bulk_create(batch, ignore_conflicts=True)

    inserted = Observation.objects.count() - before
    return read, inserted
