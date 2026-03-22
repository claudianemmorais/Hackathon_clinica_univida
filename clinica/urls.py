from django.urls import path
from . import views

urlpatterns = [
    path('agenda/', views.agenda_medico, name='agenda_medico'),
]