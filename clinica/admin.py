from django.contrib import admin
from .models import Medico, Especialidade, Agendamento

admin.site.register(Medico)
admin.site.register(Especialidade)
admin.site.register(Agendamento)
