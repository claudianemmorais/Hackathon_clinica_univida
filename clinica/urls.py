from django.urls import path
from django.contrib.auth import views as auth_views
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
    path('excluir-consulta/<int:pk>/', views.excluir_consulta, name='excluir_consulta'),
    path('cadastrar-medico/', views.cadastrar_medico, name='cadastrar_medico'),
    path('cadastrar-paciente/', views.cadastrar_paciente, name='cadastrar_paciente'),
    path('ver-disponibilidade/', views.ver_disponibilidade, name='ver_disponibilidade'),
    path('gerenciar-usuarios/', views.gerenciar_usuarios, name='gerenciar_usuarios'),
    path('editar-medico/<int:id>/', views.editar_medico, name='editar_medico'),
    path('editar-paciente/<int:id>/', views.editar_paciente, name='editar_paciente'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('api/horarios-livres/', views.buscar_horarios_livres, name='api_horarios_livres'),

]