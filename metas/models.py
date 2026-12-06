from datetime import date
from django.conf import settings
from django.db import models
from django.db.models import Sum

ESTADOS = [("activo", "Activa"), ("logrado", "Lograda"), ("pausado", "Pausada"), ("abandonado", "Abandonada")]
DEFAULT_AREAS = ["Laboral", "Académico", "Pareja", "Familia", "Amistades", "Físico"]


class Area(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField("Nombre del área", max_length=60)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["owner", "name"], name="area_unica_por_usuario")]

    def __str__(self):
        return self.name


def create_default_areas(user):
    for n in DEFAULT_AREAS:
        Area.objects.get_or_create(owner=user, name=n)


class Goal(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    area = models.ForeignKey(Area, verbose_name="Área", on_delete=models.PROTECT)
    title = models.CharField("Propósito", max_length=160)
    why = models.TextField("¿Por qué me importa?", blank=True)
    plan = models.TextField("¿Cómo lo voy a cumplir? (hábito concreto, día y hora)", blank=True)
    unit = models.CharField("Unidad de medida", max_length=40, default="veces", help_text="Ej: sesiones, horas, llamadas, libros")
    target = models.PositiveIntegerField("Meta total del año", default=1)
    start = models.DateField("Inicio", default=date(2027, 1, 1))
    due = models.DateField("Fecha límite", default=date(2027, 12, 31))
    status = models.CharField("Estado", max_length=12, choices=ESTADOS, default="activo")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["area__name", "due"]

    def __str__(self):
        return self.title

    @property
    def total(self):
        return self.checkins.aggregate(s=Sum("amount"))["s"] or 0

    @property
    def progress(self):
        return min(100, round(self.total / self.target * 100)) if self.target else 0

    @property
    def expected(self):
        today = date.today()
        if today <= self.start:
            return 0
        if today >= self.due:
            return 100
        return round((today - self.start).days / max((self.due - self.start).days, 1) * 100)

    @property
    def behind(self):
        return self.status == "activo" and self.progress < self.expected - 10


class CheckIn(models.Model):
    goal = models.ForeignKey(Goal, on_delete=models.CASCADE, related_name="checkins")
    date = models.DateField("Fecha", default=date.today)
    amount = models.PositiveIntegerField("Cantidad", default=1)
    note = models.CharField("Nota", max_length=240, blank=True)

    class Meta:
        ordering = ["-date", "-id"]


class Reminder(models.Model):
    REPEAT = [("", "No se repite"), ("semanal", "Cada semana"), ("mensual", "Cada mes")]
    goal = models.ForeignKey(Goal, on_delete=models.CASCADE, related_name="reminders")
    remind_on = models.DateField("Fecha del recordatorio")
    message = models.CharField("Mensaje", max_length=200, blank=True)
    repeat = models.CharField("Repetición", max_length=10, choices=REPEAT, blank=True, default="")
    sent = models.BooleanField(default=False)

    class Meta:
        ordering = ["remind_on"]


class Review(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField("Fecha", default=date.today)
    period = models.CharField("Periodo", max_length=40, help_text="Ej: Enero 2027, Semana 12")
    wins = models.TextField("¿Qué salió bien?")
    fails = models.TextField("¿Qué no salió y por qué?")
    adjust = models.TextField("¿Qué voy a ajustar?")
    score = models.PositiveSmallIntegerField("Nota general (1-10)", default=7)

    class Meta:
        ordering = ["-date", "-id"]
