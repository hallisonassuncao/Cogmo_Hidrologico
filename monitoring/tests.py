import tempfile
from datetime import timedelta
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Observation, Station


class ApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.station = Station.objects.create(
            id="EST-01", name="Estação Aurora", river="Rio Aurora", municipality="Vila Aurora"
        )
        Station.objects.create(id="EST-02", name="Vale", river="Rio Verde", municipality="Vale Verde")
        now = timezone.now().replace(minute=0, second=0, microsecond=0)
        # insere fora de ordem e com lacuna (sem a leitura de 3h atrás)
        for h in (10, 0, 5, 1, 2, 4):
            t = now - timedelta(hours=h)
            Observation.objects.create(station=cls.station, metric="level", observed_at=t, value=1.0 + h / 10, unit="m")
            Observation.objects.create(station=cls.station, metric="rain", observed_at=t, value=0.4, unit="mm/h")

    def setUp(self):
        self.client = APIClient()

    def test_list_stations(self):
        r = self.client.get("/api/stations")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["simulated"])
        self.assertEqual([s["id"] for s in r.json()["data"]], ["EST-01", "EST-02"])

    def test_summary(self):
        r = self.client.get("/api/stations/EST-01/summary")
        body = r.json()
        self.assertEqual(r.status_code, 200)
        self.assertTrue(body["simulated"])
        self.assertEqual(body["station"]["river"], "Rio Aurora")
        self.assertEqual(body["latest"]["level"]["unit"], "m")
        self.assertEqual(body["latest"]["rain"]["unit"], "mm/h")

    def test_summary_station_without_data(self):
        body = self.client.get("/api/stations/EST-02/summary").json()
        self.assertIsNone(body["latest"]["level"])

    def test_series_sorted_window_and_gaps(self):
        r = self.client.get("/api/stations/EST-01/series?metric=level&hours=6")
        body = r.json()
        self.assertEqual(r.status_code, 200)
        times = [p["observed_at"] for p in body["points"]]
        self.assertEqual(times, sorted(times))
        self.assertEqual(body["count"], 5)  # 0,1,2,4,5h atrás (sem 3h; 10h fora da janela)
        self.assertEqual(body["unit"], "m")
        self.assertTrue(times[0].endswith("Z"))

    def test_series_rain_unit_and_default_hours(self):
        body = self.client.get("/api/stations/EST-01/series?metric=rain").json()
        self.assertEqual(body["unit"], "mm/h")
        self.assertEqual(body["hours"], 24)

    def test_series_empty_is_200(self):
        r = self.client.get("/api/stations/EST-02/series?metric=level&hours=12")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["points"], [])

    def test_invalid_station_404(self):
        r = self.client.get("/api/stations/XXX/summary")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json()["error"]["status"], 404)
        self.assertTrue(r.json()["simulated"])

    def test_invalid_metric_400(self):
        r = self.client.get("/api/stations/EST-01/series?metric=wind")
        self.assertEqual(r.status_code, 400)
        self.assertIn("metric", r.json()["error"]["details"])

    def test_missing_metric_400(self):
        self.assertEqual(self.client.get("/api/stations/EST-01/series").status_code, 400)

    def test_hours_out_of_range_400(self):
        for h in ("0", "73", "abc", "-5"):
            r = self.client.get(f"/api/stations/EST-01/series?metric=level&hours={h}")
            self.assertEqual(r.status_code, 400, h)

    def test_docs_available(self):
        self.assertEqual(self.client.get("/api/schema/").status_code, 200)
        self.assertEqual(self.client.get("/api/docs/").status_code, 200)


class SeedLoadTests(TestCase):
    def test_load_is_idempotent(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "seed", Path(__file__).resolve().parent.parent / "scripts" / "seed.py"
        )
        seed = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(seed)

        with tempfile.TemporaryDirectory() as d:
            import sys
            argv = sys.argv
            sys.argv = ["seed.py", "--out-dir", d, "--end", "2026-12-07T10:00:00Z"]
            try:
                seed.main()
            finally:
                sys.argv = argv
            args = dict(stations=f"{d}/stations.csv", observations=f"{d}/observations.csv")
            call_command("load_observations", **args)
            self.assertEqual(Station.objects.count(), 3)
            self.assertEqual(Observation.objects.count(), 3 * 2 * 73)
            call_command("load_observations", **args)  # segunda carga: nada duplicado
            self.assertEqual(Observation.objects.count(), 3 * 2 * 73)


class RootTests(TestCase):
    def test_api_root(self):
        r = APIClient().get("/api/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("stations", r.json()["endpoints"])
