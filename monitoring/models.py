from django.db import models


class Station(models.Model):
    """Estação fictícia de monitoramento."""

    id = models.CharField(max_length=20, primary_key=True)  # ex.: EST-01
    name = models.CharField("nome", max_length=120)
    river = models.CharField("rio", max_length=120)
    municipality = models.CharField("município", max_length=120)

    class Meta:
        ordering = ["id"]
        verbose_name = "estação"
        verbose_name_plural = "estações"

    def __str__(self):
        return f"{self.id} — {self.name}"


class Observation(models.Model):
    """Leitura de uma métrica (nível ou chuva) em uma estação, em um instante UTC."""

    class Metric(models.TextChoices):
        LEVEL = "level", "Nível do rio"
        RAIN = "rain", "Chuva"

    UNITS = {Metric.LEVEL: "m", Metric.RAIN: "mm/h"}

    station = models.ForeignKey(
        Station, on_delete=models.CASCADE, related_name="observations", verbose_name="estação"
    )
    metric = models.CharField("métrica", max_length=10, choices=Metric.choices)
    observed_at = models.DateTimeField("observado em (UTC)")
    value = models.FloatField("valor")
    unit = models.CharField("unidade", max_length=10)
    source = models.CharField("origem", max_length=20, default="synthetic")

    class Meta:
        ordering = ["observed_at"]
        verbose_name = "observação"
        verbose_name_plural = "observações"
        constraints = [
            # garante que o seed possa rodar várias vezes sem duplicar linhas
            models.UniqueConstraint(
                fields=["station", "metric", "observed_at"], name="uniq_station_metric_time"
            ),
            models.CheckConstraint(
                condition=models.Q(metric__in=["level", "rain"]), name="observation_metric_valid"
            ),
        ]
        indexes = [
            models.Index(fields=["station", "metric", "observed_at"], name="obs_lookup_idx"),
        ]

    def __str__(self):
        return f"{self.station_id} {self.metric} {self.observed_at:%Y-%m-%d %H:%M} = {self.value}{self.unit}"
