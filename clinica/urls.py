from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home_page'), 
    path('agenda/', views.agenda_medico, name='agenda_medico'),
    path('gerenciar-consultas/', views.gerenciar_consultas, name='gerenciar_consultas'),
    path('editar-consulta/<int:pk>/', views.editar_consulta, name='editar_consulta'),
    path('cancelar-consulta/<int:pk>/', views.cancelar_consulta, name='cancelar_consulta'),
    path('verificar-perfil/', views.redirecionar_apos_login, name='verificar_perfil'),
    path('painel-atendente/', views.painel_atendente, name='painel_atendente'),
    path('painel-paciente/', views.painel_paciente, name='painel_paciente'),
    path('marcar-consulta/', views.marcar_consulta, name='marcar_consulta'),
    path('minhas-consultas/', views.gerenciar_consultas, name='gerenciar_consultas'),

]