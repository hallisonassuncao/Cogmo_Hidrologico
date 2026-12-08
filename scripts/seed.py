#!/usr/bin/env python3
"""Adaptação do seed.js (Node.js) para Python puro.

Gera dados sintéticos (3 estações fictícias, 73 horas de observações de nível e
chuva) e os exporta em CSV, sem depender de Django ou de bibliotecas externas.

Uso:
    python scripts/seed.py                      # termina na hora cheia atual (UTC)
    python scripts/seed.py --end 2026-12-07T10:00:00Z   # hora final fixa (saída reproduzível)

Saídas (pasta data/ por padrão):
    stations.csv      id,name,river,municipality
    observations.csv  station_id,metric,observed_at,value,unit,source
"""
import argparse
import csv
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

STATIONS = [
    {"id": "EST-01", "name": "Estação Aurora", "river": "Rio Aurora", "municipality": "Vila Aurora"},
    {"id": "EST-02", "name": "Estação Vale Verde", "river": "Rio Verde", "municipality": "Vale Verde"},
    {"id": "EST-03", "name": "Estação Campo Alto", "river": "Rio do Campo", "municipality": "Campo Alto"},
<<<<<<< HEAD
    {"id": "EST-04", "name": "Estação Santa Clara", "river": "Rio Santa Clara", "municipality": "Santa Clara"},
    {"id": "EST-05", "name": "Estação Boa Vista", "river": "Rio Boa Vista", "municipality": "Boa Vista"},
    {"id": "EST-06", "name": "Estação Serra Azul", "river": "Rio Azul", "municipality": "Serra Azul"},
    {"id": "EST-07", "name": "Estação Lago Norte", "river": "Rio do Norte", "municipality": "Lago Norte"},
    {"id": "EST-08", "name": "Estação Rio Branco", "river": "Rio Branco", "municipality": "Vila Branca"},
    {"id": "EST-09", "name": "Estação Bela Vista", "river": "Rio das Flores", "municipality": "Bela Vista"},
    {"id": "EST-10", "name": "Estação Nova Esperança", "river": "Rio Esperança", "municipality": "Nova Esperança"},
    {"id": "EST-11", "name": "Estação Monte Alegre", "river": "Rio Alegre", "municipality": "Monte Alegre"},
    {"id": "EST-12", "name": "Estação Pedra Branca", "river": "Rio das Pedras", "municipality": "Pedra Branca"},
    {"id": "EST-13", "name": "Estação Jardim das Águas", "river": "Rio Cristalino", "municipality": "Jardim das Águas"},
    {"id": "EST-14", "name": "Estação São Miguel", "river": "Rio São Miguel", "municipality": "São Miguel"},
    {"id": "EST-15", "name": "Estação Horizonte", "river": "Rio Horizonte", "municipality": "Novo Horizonte"},
    {"id": "EST-16", "name": "Estação Cachoeira", "river": "Rio das Cachoeiras", "municipality": "Vila Cachoeira"},
    {"id": "EST-17", "name": "Estação Serra Dourada", "river": "Rio Dourado", "municipality": "Serra Dourada"},
    {"id": "EST-18", "name": "Estação Vale do Sol", "river": "Rio do Sol", "municipality": "Vale do Sol"},
    {"id": "EST-19", "name": "Estação Porto Seguro", "river": "Rio das Palmeiras", "municipality": "Porto Seguro"},
    {"id": "EST-20", "name": "Estação Água Limpa", "river": "Rio Água Limpa", "municipality": "Água Limpa"},
=======
    {"id": "EST-04", "name": "Estação Serra Azul", "river": "Rio Azul", "municipality": "Serra Azul"},
    {"id": "EST-05", "name": "Estação Pedra Clara", "river": "Rio Claro", "municipality": "Pedra Clara"},
    {"id": "EST-06", "name": "Estação Foz do Norte", "river": "Rio Norte", "municipality": "Foz do Norte"},
>>>>>>> e8a5ff3160c371dba1cae3173ed8abbf8c68ef06
]

HOURS_BACK = 72  # 73 pontos por estação/métrica (índices 0..72)


def fmt_js_iso(dt):
    """Mesmo formato do Date.toISOString() do JavaScript: 2026-12-07T10:00:00.000Z."""
    return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def js_round2(x):
    """Equivalente a Number(x.toFixed(2)) do JS (arredonda metade para longe do zero)."""
    return float(f"{x:.2f}")


def level_at(index, station_index):
    return 1.05 + station_index * 0.24 + 0.08 * math.sin(index / 5 + station_index)


def rain_at(index, station_index):
    if (index + station_index * 7) % 17 < 3:
        return 0.4 + ((index + station_index) % 4) * 0.35
    return 0.0


def end_hour(arg):
    if arg:
        dt = datetime.fromisoformat(arg.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)
    return datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)


def generate_observations(end):
    rows = []
    for index in range(HOURS_BACK + 1):
        ts = fmt_js_iso(end - timedelta(hours=HOURS_BACK - index))
        for station_index, station in enumerate(STATIONS):
            rows.append([station["id"], "level", ts, js_round2(level_at(index, station_index)), "m", "synthetic"])
            rows.append([station["id"], "rain", ts, js_round2(rain_at(index, station_index)), "mm/h", "synthetic"])
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--end", help="Hora final ISO 8601 (padrão: hora cheia atual em UTC)")
    parser.add_argument("--out-dir", default=str(Path(__file__).resolve().parent.parent / "data"))
    args = parser.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    with open(out / "stations.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["id", "name", "river", "municipality"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(STATIONS)

    rows = generate_observations(end_hour(args.end))
    with open(out / "observations.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["station_id", "metric", "observed_at", "value", "unit", "source"])
        writer.writerows(rows)

    print(f"Amostra simulada pronta em {out} ({len(STATIONS)} estações, {len(rows)} observações).")


if __name__ == "__main__":
    main()
