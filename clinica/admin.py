from django.contrib import admin
from .models import Medico, Especialidade, Agendamento, Paciente, Atendente

admin.site.register(Medico)
admin.site.register(Especialidade)
admin.site.register(Agendamento)
admin.site.register(Paciente)
admin.site.register(Atendente)
