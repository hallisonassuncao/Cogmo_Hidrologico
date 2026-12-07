from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from monitoring import services


class Command(BaseCommand):
    help = "Carrega stations.csv e observations.csv (gerados por scripts/seed.py) no banco, sem duplicar linhas."

    def add_arguments(self, parser):
        data_dir = Path(settings.BASE_DIR) / "data"
        parser.add_argument("--stations", default=str(data_dir / "stations.csv"))
        parser.add_argument("--observations", default=str(data_dir / "observations.csv"))

    def handle(self, *args, **opts):
        for key in ("stations", "observations"):
            if not Path(opts[key]).exists():
                raise CommandError(
                    f"Arquivo não encontrado: {opts[key]}. Rode antes: python scripts/seed.py"
                )
        new_stations = services.load_stations_csv(opts["stations"])
        read, inserted = services.load_observations_csv(opts["observations"])
        self.stdout.write(self.style.SUCCESS(
            f"Estações novas: {new_stations}. Observações lidas: {read}; inseridas: {inserted}; "
            f"ignoradas (já existiam): {read - inserted}."
        ))
