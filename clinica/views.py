from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from .models import Agendamento, Medico, Especialidade, Atendente, Paciente
from .forms import AgendamentoForm
from django.shortcuts import get_object_or_404, redirect
import json
from django.core.serializers.json import DjangoJSONEncoder

@login_required
def agenda_medico(request):
    # Buscamos o perfil de médico do usuário logado
    medico = Medico.objects.get(usuario=request.user)
    # Pegamos todos os agendamentos desse médico
    consultas = Agendamento.objects.filter(medico=medico).order_by('data_hora')
    
    return render(request, 'clinica/agenda.html', {'consultas': consultas, 'medico': medico})

@login_required
def painel_paciente(request):
    # Aqui buscamos o perfil do paciente logado
    paciente = get_object_or_404(Paciente, usuario=request.user)
    return render(request, 'clinica/painel_paciente.html', {'paciente': paciente})

@login_required
def marcar_consulta(request):
    if request.method == "POST":
        form = AgendamentoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('painel_paciente')
    else:
        # Já deixamos o paciente selecionado automaticamente no form
        paciente = get_object_or_404(Paciente, usuario=request.user)
        form = AgendamentoForm(initial={'paciente': paciente})
    
    medicos_data = list(Medico.objects.values('id', 'nome', 'especialidade_id'))
    
    context = {
        'form': form,
        'especialidades': Especialidade.objects.all(),
        'medicos_json': json.dumps(medicos_data, cls=DjangoJSONEncoder),
    }
    return render(request, 'clinica/marcar_consulta.html', context)

@login_required
def painel_atendente(request):
    # Verificação de segurança: só atendentes entram aqui
    is_atendente = Atendente.objects.filter(usuario=request.user).exists()
    if not is_atendente:
        return render(request, 'clinica/erro_permissao.html') # Crie este template simples depois
        
    return render(request, 'clinica/painel_atendente.html')
@login_required
def gerenciar_consultas(request):
    search_query = request.GET.get('search', '')
    usuario = request.user
    
    # Identificamos o perfil
    is_paciente = Paciente.objects.filter(usuario=usuario).exists()
    is_atendente = Atendente.objects.filter(usuario=usuario).exists()

    if is_paciente:
        paciente_logado = Paciente.objects.get(usuario=usuario)
        consultas = Agendamento.objects.filter(paciente=paciente_logado)
    else:
        consultas = Agendamento.objects.all()

    if search_query:
        consultas = consultas.filter(
            Q(medico__nome__icontains=search_query) | 
            Q(paciente__nome__icontains=search_query)
        )

    # Preparamos os dados dos médicos para o JavaScript do Modal
    medicos_data = list(Medico.objects.values('id', 'nome', 'especialidade_id'))

    context = {
        'consultas': consultas.order_by('data_hora'),
        'is_paciente': is_paciente,   
        'is_atendente': is_atendente, 
        'especialidades': Especialidade.objects.all(),
        'medicos_json': json.dumps(medicos_data, cls=DjangoJSONEncoder), # Adicione esta linha!
    }
    return render(request, 'clinica/gerenciar_consultas.html', context)

@login_required
def editar_consulta(request, pk):
    consulta = get_object_or_404(Agendamento, pk=pk)
    if request.method == "POST":
        form = AgendamentoForm(request.POST, instance=consulta)
        if form.is_valid():
            form.save()
            return redirect('gerenciar_consultas')
    else:
        form = AgendamentoForm(instance=consulta)
    return render(request, 'clinica/form_consulta.html', {'form': form})

@login_required
def cancelar_consulta(request, pk):
    consulta = get_object_or_404(Agendamento, pk=pk)
    if request.method == "POST":
        consulta.delete()
        return redirect('gerenciar_consultas')
    return render(request, 'clinica/confirmar_cancelamento.html', {'consulta': consulta})

def home_page(request):
    return render(request, 'clinica/home.html')

@login_required
def redirecionar_apos_login(request):
    usuario = request.user

    # 1. É Atendente?
    if Atendente.objects.filter(usuario=usuario).exists():
        return redirect('painel_atendente')

    # 2. É Médico?
    if Medico.objects.filter(usuario=usuario).exists():
        return redirect('agenda_medico')

    # 3. É Paciente?
    if Paciente.objects.filter(usuario=usuario).exists():
        return redirect('painel_paciente')

    # 4. Se for um Admin (Superusuário) que não tem perfil vinculado
    return redirect('/admin/')
