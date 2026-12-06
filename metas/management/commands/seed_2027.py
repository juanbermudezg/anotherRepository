from datetime import date
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from metas.models import Goal, Area, create_default_areas

NOMBRES = {'laboral':'Laboral','academico':'Académico','pareja':'Pareja','familia':'Familia','amistad':'Amistades','fisico':'Físico'}

E, J, D = date(2027, 1, 1), date(2027, 6, 30), date(2027, 12, 31)
SEEDS = [
 ("laboral", "Volver a un rol de AI Engineer", "Mi base es IA/agentes; quiero que sea mi trabajo diario.", "2 postulaciones por semana + 1 mensaje de networking. Domingos 8 pm: revisar pipeline.", "postulaciones", 50, E, J),
 ("laboral", "Publicar 3 proyectos de IA con README y demo", "Un portafolio visible vale más que una línea en la HV.", "Agente RAG, agente de voz y clasificador BERT. Un proyecto cada 6 semanas.", "proyectos", 3, E, J),
 ("laboral", "Segunda certificación cloud o de IA", "Complementa AWS Cloud Practitioner.", "5 h por semana de estudio, examen en el mes 6.", "horas", 100, E, J),
 ("academico", "Francés: pasar de B1 a B2 (DELF B2)", "Ya tengo base; es la ganancia más rápida.", "30 min diarios + 1 conversación semanal con hablante nativo.", "horas", 150, E, D),
 ("academico", "Empezar portugués desde cero hasta A2", "Cercano al español: resultados rápidos y motivadores.", "Lección diaria de 20 min + 1 podcast semanal.", "lecciones", 120, E, J),
 ("academico", "Enviar un segundo artículo a una revista indexada", "Sigue la línea de investigación del artículo en Forecasting.", "Borrador en el mes 3, revisión en el mes 5, envío en el mes 6.", "borradores", 3, E, J),
 ("academico", "Leer 12 libros", "Un libro al mes.", "20 páginas diarias antes de dormir.", "libros", 12, E, D),
 ("pareja", "Una cita semanal con Yuli", "Tiempo de calidad, sin celular.", "Definir el plan los jueves. Alternar quién propone.", "citas", 48, E, D),
 ("pareja", "Conversación mensual '¿cómo vamos?'", "Hablar de lo bueno y lo que ajustar antes de que pese.", "Primer sábado de cada mes.", "conversaciones", 12, E, D),
 ("pareja", "Un viaje corto juntos", "Crear recuerdos fuera de la rutina.", "Ahorrar mes a mes y fijar fecha en el mes 2.", "viajes", 1, E, D),
 ("pareja", "Aprender a bailar (salsa/bachata) en pareja", "Algo nuevo que podemos disfrutar juntos.", "Clase semanal; practicar 15 min en casa.", "clases", 40, E, D),
 ("familia", "Llamar a mamá y a papá cada semana", "Mantener cercanía a la distancia.", "Domingo: mamá. Miércoles: papá.", "llamadas", 100, E, D),
 ("familia", "Visitar Ibagué (papá y Stefanie) cada 2 meses", "Presencia, no solo mensajes.", "Reservar el puente festivo más cercano.", "visitas", 6, E, D),
 ("familia", "Visitar La Capilla (mamá y Juan Manuel) cada 2 meses", "Estar presente.", "Alternar con las visitas a Ibagué.", "visitas", 6, E, D),
 ("familia", "Un plan mensual a solas con Juan Manuel", "Ser un buen referente para mi hermano menor.", "Deporte, cine o un proyecto juntos.", "planes", 12, E, D),
 ("amistad", "Ver a un amigo dos veces al mes", "Las amistades se cuidan con tiempo.", "Agendar al inicio del mes.", "encuentros", 24, E, D),
 ("amistad", "Retomar 5 amistades dormidas", "Volver a conectar con gente que valoro.", "Un mensaje personal por semana hasta completar 5.", "amigos", 5, E, J),
 ("fisico", "Ejercicio 3 veces por semana", "Energía, foco y salud.", "Lun-mié-vie 6 am, 40 min.", "sesiones", 150, E, D),
 ("fisico", "Dormir 7 horas o más", "Sin sueño nada de lo demás se sostiene.", "Pantallas fuera a las 10 pm.", "noches", 250, E, D),
 ("fisico", "Chequeo médico y odontológico", "Prevención.", "Pedir cita en enero y en julio.", "chequeos", 2, E, D),
]

class Command(BaseCommand):
    help = "Crea propósitos sugeridos para 2027: python manage.py seed_2027 <usuario>"
    def add_arguments(self, parser):
        parser.add_argument("username")
    def handle(self, *a, **o):
        user = get_user_model().objects.get(username=o["username"])
        create_default_areas(user)
        for area, title, why, plan, unit, target, s, d in SEEDS:
            Goal.objects.get_or_create(owner=user, title=title, defaults=dict(area=Area.objects.get(owner=user, name=NOMBRES[area]), why=why, plan=plan, unit=unit, target=target, start=s, due=d))
        self.stdout.write(self.style.SUCCESS(f"{len(SEEDS)} propósitos listos."))
