from django import forms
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
            'data_hora': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, 
                format='%Y-%m-%dT%H:%M'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['data_hora'].input_formats = ('%Y-%m-%dT%H:%M',)

def validar_disponibilidade(medico, data_hora):
    dia_semana = data_hora.weekday()
    horario_agendado = data_hora.time()

    horarios_medico = Disponibilidade.objects.filter(
        medico=medico, 
        dia_semana=dia_semana
    )

    if not horarios_medico.exists():
        raise forms.ValidationError(f"O Dr. {medico.nome} não atende neste dia da semana.")

    esta_no_horario = False
    for h in horarios_medico:
        if h.horario_inicio <= horario_agendado <= h.horario_fim:
            esta_no_horario = True
            break
    
    if not esta_no_horario:
        raise forms.ValidationError(f"O Dr. {medico.nome} atende apenas entre os horários cadastrados.")

    conflito = Agendamento.objects.filter(medico=medico, data_hora=data_hora).exists()
    if conflito:
        raise forms.ValidationError("Este horário já está ocupado por outro paciente.")
