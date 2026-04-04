from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Agendamento, Medico, Especialidade, Atendente, Paciente, Disponibilidade
from .forms import AgendamentoForm
from django.core.serializers.json import DjangoJSONEncoder
from django.shortcuts import get_object_or_404, redirect
import json
import re
from django.http import JsonResponse
from datetime import datetime, timedelta


def cpf_valido(cpf):
    # Remove qualquer caractere que não seja número
    cpf = re.sub(r'\D', '', cpf)
    
    # Verifica se tem exatamente 11 dígitos
    if len(cpf) != 11:
        return False
    
    # Verifica se não é uma sequência de números repetidos (ex: 111.111.111-11)
    if cpf == cpf[0] * 11:
        return False
        
    return cpf # Retorna o CPF limpo (só números)

def buscar_horarios_livres(request):
    medico_id = request.GET.get('medico')
    data_str = request.GET.get('data')
    
    if not medico_id or not data_str:
        return JsonResponse({'horarios': []})

    try:
        data_selecionada = datetime.strptime(data_str, '%Y-%m-%d').date()
        dia_semana = data_selecionada.weekday() 
        
        # Filtra a disponibilidade do médico para o dia da semana
        disponibilidades = Disponibilidade.objects.filter(medico_id=medico_id, dia_semana=dia_semana)
        
        if not disponibilidades.exists():
            return JsonResponse({'erro': 'O médico não atende neste dia da semana.'}, status=400)

        horarios_possiveis = []
        for disp in disponibilidades:
            # IMPORTANTE: Use 'horario_inicio' e 'horario_fim' se forem esses os nomes no seu Model
            atual = datetime.combine(data_selecionada, disp.horario_inicio)
            fim = datetime.combine(data_selecionada, disp.horario_fim)
            
            while atual < fim:
                horarios_possiveis.append(atual.strftime('%H:%M'))
                atual += timedelta(hours=1) # Consultas de 1 em 1 hora

        # Busca horários que já possuem agendamento para este médico nesta data
        ocupados = Agendamento.objects.filter(
            medico_id=medico_id, 
            data_hora__date=data_selecionada
        ).values_list('data_hora__time', flat=True)
        
        ocupados_str = [t.strftime('%H:%M') for t in ocupados]
        
        # Filtra apenas os que não estão ocupados
        horarios_livres = [h for h in horarios_possiveis if h not in ocupados_str]

        return JsonResponse({'horarios': sorted(horarios_livres)})
        
    except Exception as e:
        # Se algo der errado no servidor, retorna o erro para o console do navegador
        return JsonResponse({'erro': str(e)}, status=500)

@login_required
def agenda_medico(request):
    medico = get_object_or_404(Medico, usuario=request.user)
    data_selecionada = request.GET.get('data_filtro')
    
    consultas = Agendamento.objects.filter(medico=medico).order_by('data_hora')

    if data_selecionada:
        consultas = consultas.filter(data_hora__date=data_selecionada)

    # Lógica para salvar prontuário via POST (usando AJAX ou form simples)
    if request.method == "POST":
        consulta_id = request.POST.get('consulta_id')
        consulta = get_object_or_404(Agendamento, id=consulta_id, medico=medico)
        consulta.prescricao = request.POST.get('prescricao')
        consulta.observacoes = request.POST.get('observacoes')
        consulta.realizada = 'realizada' in request.POST
        consulta.save()
        messages.success(request, "Prontuário atualizado!")
        return redirect('agenda_medico')

    return render(request, 'clinica/agenda_medico.html', {
        'medico': medico,
        'consultas': consultas,
        'data_selecionada': data_selecionada
    })

@login_required
def painel_paciente(request):
    # Aqui buscamos o perfil do paciente logado
    paciente = get_object_or_404(Paciente, usuario=request.user)
    return render(request, 'clinica/painel_paciente.html', {'paciente': paciente})

@login_required
def painel_atendente(request):
    # Verificação de segurança: só atendentes entram aqui
    is_atendente = Atendente.objects.filter(usuario=request.user).exists()
    if not is_atendente:
        return render(request, 'clinica/erro_permissao.html') # Crie este template simples depois
        
    return render(request, 'clinica/painel_atendente.html')

@login_required
def marcar_consulta(request):
    medicos = Medico.objects.all()
    atendente = Atendente.objects.filter(usuario=request.user).first()
    pacientes = Paciente.objects.all() if atendente else None
    especialidades = Especialidade.objects.all()

    if atendente:
        pacientes = Paciente.objects.all()
    else:
        pacientes = Paciente.objects.filter(usuario=request.user)

    medicos_data = list(Medico.objects.values('id', 'nome', 'especialidade_id'))
    medicos_json = json.dumps(medicos_data, cls=DjangoJSONEncoder)

    if request.method == "POST":
        medico_id = request.POST.get('medico')
        data_hora = request.POST.get('data_hora')
        observacoes = request.POST.get('observacoes')

        # Lógica para definir o paciente
        if atendente:
            paciente_id = request.POST.get('paciente')
            paciente = get_object_or_404(Paciente, id=paciente_id)
        else:
            paciente = get_object_or_404(Paciente, usuario=request.user)

        Agendamento.objects.create(
            paciente=paciente,
            medico_id=medico_id,
            data_hora=data_hora,
            observacoes=observacoes
        )
        messages.success(request, f"Consulta agendada com sucesso para {paciente.nome}!")
        
        return redirect('painel_atendente' if atendente else 'painel_paciente')

    return render(request, 'clinica/marcar_consulta.html', {
        'medicos': medicos,
        'pacientes': pacientes,
        'especialidades': especialidades,      
        'medicos_json': medicos_json,         
        'is_atendente': atendente is not None,
        'editando': False
    })

@login_required
def editar_consulta(request, pk):
    consulta = get_object_or_404(Agendamento, pk=pk)
    pacientes = Paciente.objects.all() 
    especialidades = Especialidade.objects.all()
    is_atendente = Atendente.objects.filter(usuario=request.user).exists()
    
    if request.method == "POST":
        form = AgendamentoForm(request.POST, instance=consulta)
        if form.is_valid():
            form.save()
            messages.success(request, "Consulta atualizada!")
            return redirect('gerenciar_consultas')
    else:
        form = AgendamentoForm(instance=consulta)

    medicos_data = list(Medico.objects.values('id', 'nome', 'especialidade_id'))
    context = {
        'form': form,
        'pacientes': pacientes,
        'especialidades': especialidades,
        'medicos_json': json.dumps(medicos_data, cls=DjangoJSONEncoder),
        'editando': True,
        'is_atendente': is_atendente # Importante para o botão Cancelar no HTML
    }
    return render(request, 'clinica/marcar_consulta.html', context)

@login_required
def excluir_consulta(request, pk):
    # Verifica se é atendente ou superusuário
    is_atendente = Atendente.objects.filter(usuario=request.user).exists()
    if not request.user.is_staff and not is_atendente:
        messages.error(request, "Apenas a recepção pode excluir consultas.")
        return redirect('gerenciar_consultas')

    consulta = get_object_or_404(Agendamento, pk=pk)
    if request.method == "POST":
        consulta.delete()
        messages.success(request, "Agendamento removido!")
    return redirect('gerenciar_consultas')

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
        'medicos_json': json.dumps(medicos_data, cls=DjangoJSONEncoder), 
    }
    return render(request, 'clinica/gerenciar_consultas.html', context)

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
def cadastrar_paciente(request):
    if not Atendente.objects.filter(usuario=request.user).exists():
        return redirect('home_page')

    if request.method == "POST":
        nome = request.POST.get('nome')
        cpf_bruto = request.POST.get('cpf')
        telefone = request.POST.get('telefone')
        data_nasc = request.POST.get('data_nascimento')
        email = request.POST.get('email')
        
        # 1. Validação de formato de CPF
        cpf_limpo = cpf_valido(cpf_bruto)
        if not cpf_limpo:
            messages.error(request, "CPF inválido! Digite os 11 números corretamente.")
            return render(request, 'clinica/cadastrar_paciente.html', {'dados': request.POST})

        # 2. Verificação de Duplicidade (Tratando o IntegrityError)
        if User.objects.filter(username=cpf_limpo).exists():
            messages.error(request, "Este CPF já está cadastrado no sistema!")
            return render(request, 'clinica/cadastrar_paciente.html', {'dados': request.POST})

        # 3. Criação Segura
        try:
            user_paciente = User.objects.create_user(
                username=cpf_limpo, 
                email=email, 
                password=f"{cpf_limpo}123"
            )
            
            Paciente.objects.create(
                usuario=user_paciente, 
                nome=nome, 
                cpf=cpf_limpo,
                telefone=telefone, 
                data_nascimento=data_nasc, 
                email=email
            )
            messages.success(request, f"Paciente {nome} cadastrado com sucesso!")
            return redirect('painel_atendente')
        except Exception as e:
            messages.error(request, f"Erro ao salvar: {e}")
            return render(request, 'clinica/cadastrar_paciente.html', {'dados': request.POST})

    return render(request, 'clinica/cadastrar_paciente.html')

@login_required
def cadastrar_medico(request):
    if not Atendente.objects.filter(usuario=request.user).exists():
        return redirect('home_page')

    especialidades = Especialidade.objects.all()
    dias_semana_list = Disponibilidade.DIAS_SEMANA

    if request.method == "POST":
        nome = request.POST.get('nome')
        cpf_bruto = request.POST.get('cpf')
        data_nasc = request.POST.get('data_nascimento')
        email = request.POST.get('email')
        esp_id = request.POST.get('especialidade')
        telefone = request.POST.get('telefone')
        
        # 1. Validação de formato de CPF
        cpf_limpo = cpf_valido(cpf_bruto)
        if not cpf_limpo:
            messages.error(request, "CPF inválido!")
            return render(request, 'clinica/cadastrar_medico.html', {
                'especialidades': especialidades, 'dias_semana': dias_semana_list, 'dados': request.POST
            })

        # 2. Verificação de Duplicidade (Fundamental para evitar erro de banco)
        if User.objects.filter(username=cpf_limpo).exists():
            messages.error(request, "Este CPF já possui cadastro (como médico ou paciente).")
            return render(request, 'clinica/cadastrar_medico.html', {
                'especialidades': especialidades, 'dias_semana': dias_semana_list, 'dados': request.POST
            })

        # 3. Criação do Médico e Agenda
        try:
            user_medico = User.objects.create_user(
                username=cpf_limpo, 
                email=email, 
                password=f"{cpf_limpo}123"
            )
            
            medico = Medico.objects.create(
                usuario=user_medico, 
                nome=nome, 
                cpf=cpf_limpo, 
                data_nascimento=data_nasc, 
                email=email, 
                telefone=telefone,
                especialidade_id=esp_id
            )

            # Lógica para Múltiplos Dias de Agenda
            dias = request.POST.getlist('dia_semana')
            inicios = request.POST.getlist('horario_inicio')
            fims = request.POST.getlist('horario_fim')

            for i in range(len(dias)):
                if dias[i] and inicios[i] and fims[i]:
                    Disponibilidade.objects.create(
                        medico=medico, 
                        dia_semana=dias[i], 
                        horario_inicio=inicios[i], 
                        horario_fim=fims[i]
                    )

            messages.success(request, f"Dr. {nome} cadastrado com sucesso!")
            return redirect('painel_atendente')
            
        except Exception as e:
            messages.error(request, f"Ocorreu um erro: {e}")
            return render(request, 'clinica/cadastrar_medico.html', {
                'especialidades': especialidades, 'dias_semana': dias_semana_list, 'dados': request.POST
            })

    return render(request, 'clinica/cadastrar_medico.html', {
        'especialidades': especialidades, 
        'dias_semana': dias_semana_list
    })

@login_required
def ver_disponibilidade(request):
    # Pegamos todos os agendamentos cadastrados
    consultas = Agendamento.objects.all().order_by('data_hora')
    
    # Pegamos filtros via GET (da URL)
    medico_id = request.GET.get('medico')
    paciente_id = request.GET.get('paciente')
    data_filtro = request.GET.get('data')

    if medico_id:
        consultas = consultas.filter(medico_id=medico_id)
    if paciente_id:
        consultas = consultas.filter(paciente_id=paciente_id)
    if data_filtro:
        consultas = consultas.filter(data_hora__date=data_filtro)

    context = {
        'consultas': consultas,
        'medicos': Medico.objects.all(),
        'pacientes': Paciente.objects.all(),
    }
    return render(request, 'clinica/disponibilidade_medico.html', context)

@login_required
def gerenciar_usuarios(request):
    medicos = Medico.objects.all()
    pacientes = Paciente.objects.all()
    return render(request, 'clinica/gerenciar_usuarios.html', {
        'medicos': medicos, 
        'pacientes': pacientes
    })

@login_required
def editar_medico(request, id):
    medico = get_object_or_404(Medico, id=id)
    especialidades = Especialidade.objects.all()
    # Buscamos todas as disponibilidades do médico
    disponibilidades = Disponibilidade.objects.filter(medico=medico)
    dias_semana = Disponibilidade.DIAS_SEMANA

    if request.method == "POST":
        medico.nome = request.POST.get('nome')
        medico.email = request.POST.get('email')
        medico.especialidade_id = request.POST.get('especialidade')
        medico.save()

        # Pegamos as listas de dados da agenda (múltiplos campos)
        dias = request.POST.getlist('dia_semana')
        inicios = request.POST.getlist('horario_inicio')
        fims = request.POST.getlist('horario_fim')

        # Para editar múltiplos, o caminho mais seguro é remover os antigos e criar os novos
        disponibilidades.delete()

        for i in range(len(dias)):
            # Só cria se o dia for selecionado e os horários preenchidos
            if dias[i] and inicios[i] and fims[i]:
                Disponibilidade.objects.create(
                    medico=medico, 
                    dia_semana=dias[i], 
                    horario_inicio=inicios[i], 
                    horario_fim=fims[i]
                )

        messages.success(request, "Cadastro e agenda atualizados com sucesso!")
        return redirect('gerenciar_usuarios')
        
    return render(request, 'clinica/editar_medico.html', {
        'medico': medico, 
        'especialidades': especialidades,
        'disponibilidades': disponibilidades, # Passando a lista completa
        'dias_semana': dias_semana
    })

@login_required
def editar_paciente(request, id):
    paciente = get_object_or_404(Paciente, id=id)
    
    if request.method == "POST":
        paciente.nome = request.POST.get('nome')
        paciente.telefone = request.POST.get('telefone')
        paciente.email = request.POST.get('email')
        paciente.save()
        messages.success(request, "Dados do paciente atualizados!")
        return redirect('gerenciar_usuarios')
        
    return render(request, 'clinica/editar_paciente.html', {'paciente': paciente})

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
