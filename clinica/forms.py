from django import forms
from datetime import time
from .models import Medico, Paciente, Agendamento, Disponibilidade

class MedicoForm(forms.ModelForm):
    class Meta:
        model = Medico
        fields = ['nome', 'cpf', 'especialidade', 'usuario']

class PacienteForm(forms.ModelForm):
    class Meta:
        model = Paciente
        fields = ['nome', 'cpf', 'data_nascimento', 'telefone', 'email']

class AgendamentoForm(forms.ModelForm):
    class Meta:
        model = Agendamento
        fields = ['medico', 'paciente', 'data_hora', 'observacoes']
        widgets = {
            # Isso força o navegador a mostrar o calendário e o relógio
            'data_hora': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, 
                format='%Y-%m-%dT%H:%M'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Garante que o formato de entrada seja compatível
        self.fields['data_hora'].input_formats = ('%Y-%m-%dT%H:%M',)

def validar_disponibilidade(medico, data_hora):
    # 1. Descobrir o dia da semana (0=Segunda, 1=Terça...)
    dia_semana = data_hora.weekday()
    horario_agendado = data_hora.time()

    # 2. Buscar se o médico atende nesse dia
    horarios_medico = Disponibilidade.objects.filter(
        medico=medico, 
        dia_semana=dia_semana
    )

    if not horarios_medico.exists():
        raise forms.ValidationError(f"O Dr. {medico.nome} não atende neste dia da semana.")

    # 3. Verificar se o horário está dentro da faixa (Ex: 08:00 às 11:00)
    esta_no_horario = False
    for h in horarios_medico:
        if h.horario_inicio <= horario_agendado <= h.horario_fim:
            esta_no_horario = True
            break
    
    if not esta_no_horario:
        raise forms.ValidationError(f"O Dr. {medico.nome} atende apenas entre os horários cadastrados.")

    # 4. Verificar se JÁ EXISTE consulta nesse exato momento
    conflito = Agendamento.objects.filter(medico=medico, data_hora=data_hora).exists()
    if conflito:
        raise forms.ValidationError("Este horário já está ocupado por outro paciente.")
