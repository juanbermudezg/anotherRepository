# Propósitos 2027 (Django + PostgreSQL/Neon)

## Local
    python -m venv .venv && .venv\Scripts\activate    (Linux/macOS: source .venv/bin/activate)
    pip install -r requirements.txt
    copia .env.example a .env y completa DATABASE_URL (sin ella usa SQLite)
    python manage.py migrate
    python manage.py runserver
Entra a /registro/ para crear tu cuenta (cada cuenta nueva empieza vacía, solo con las 6 áreas base).
Opcional: `python manage.py seed_2027 TU_USUARIO` carga propósitos sugeridos.

## Recordatorios por correo
Define EMAIL_HOST, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD y DEFAULT_FROM_EMAIL (ver .env.example).
Sin EMAIL_HOST los correos se imprimen en la consola. Prueba: `python manage.py send_reminders`.
Se envían a la dirección con que cada usuario se registró. Debe ejecutarse una vez al día:
en Clever Cloud lo hace `clevercloud/cron.json` (13:00 UTC = 8:00 a. m. en Colombia).

## Clever Cloud
Variables: SECRET_KEY, DEBUG=0, DATABASE_URL (Neon), ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS,
CC_PYTHON_MODULE=propositos.wsgi:application, CC_PYTHON_MANAGE_TASKS=migrate, collectstatic --noinput,
y las variables EMAIL_*.
