from django import forms
from .models import Medico, Paciente, Agendamento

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
