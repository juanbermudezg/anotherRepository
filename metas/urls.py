from django.urls import path
from . import views
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("registro/", views.signup, name="signup"),
    path("areas/", views.areas, name="areas"),
    path("areas/<int:pk>/eliminar/", views.area_delete, name="area_delete"),
    path("metas/", views.goal_list, name="goal_list"),
    path("metas/nueva/", views.goal_edit, name="goal_new"),
    path("metas/<int:pk>/", views.goal_detail, name="goal_detail"),
    path("metas/<int:pk>/editar/", views.goal_edit, name="goal_edit"),
    path("metas/<int:pk>/eliminar/", views.goal_delete, name="goal_delete"),
    path("recordatorios/<int:pk>/eliminar/", views.reminder_delete, name="reminder_delete"),
    path("cronograma/", views.timeline, name="timeline"),
    path("auditoria/", views.audit, name="audit"),
]
