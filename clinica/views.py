from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Agendamento, Medico

@login_required
def agenda_medico(request):
    # Buscamos o perfil de médico do usuário logado
    medico = Medico.objects.get(usuario=request.user)
    # Pegamos todos os agendamentos desse médico
    consultas = Agendamento.objects.filter(medico=medico).order_by('data_hora')
    
    return render(request, 'clinica/agenda.html', {'consultas': consultas, 'medico': medico})