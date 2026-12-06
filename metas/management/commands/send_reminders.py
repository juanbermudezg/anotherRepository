import calendar
from datetime import date, timedelta
from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.utils import timezone
from metas.models import Reminder


def next_month(d):
    carry, m = divmod(d.month, 12)
    y, m = d.year + carry, m + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


class Command(BaseCommand):
    help = "Envía por correo los recordatorios vencidos. Ejecútalo una vez al día."

    def handle(self, *a, **o):
        today, enviados = timezone.localdate(), 0
        for r in Reminder.objects.filter(sent=False, remind_on__lte=today).select_related("goal__owner", "goal__area"):
            g, u = r.goal, r.goal.owner
            if u.email:
                body = (f"Hola {u.username},\n\nRecordatorio para tu propósito: {g.title} ({g.area.name})\n"
                        f"{r.message + chr(10) if r.message else ''}"
                        f"Vas en {g.progress}% ({g.total} de {g.target} {g.unit}); según la fecha deberías ir en {g.expected}%.\n"
                        f"{('Tu plan: ' + g.plan) if g.plan else ''}\n\nTú puedes. Registra tu avance hoy.")
                send_mail(f"Recordatorio: {g.title}", body, None, [u.email])
                enviados += 1
            if r.repeat:
                step = timedelta(days=7) if r.repeat == "semanal" else None
                nxt = r.remind_on + step if step else next_month(r.remind_on)
                while nxt <= today:  # si el cron estuvo apagado, salta al próximo día futuro
                    nxt = nxt + step if step else next_month(nxt)
                r.remind_on = nxt
            else:
                r.sent = True
            r.save()
        self.stdout.write(f"{enviados} correo(s) enviado(s).")
