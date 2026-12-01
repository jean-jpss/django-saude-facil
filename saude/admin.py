from django.contrib import admin
from .models import Agendamento, Clinica, Especialidade, Paciente, Profissional, ProfissionalClinica, Usuario

for modelo in (Usuario, Paciente, Clinica, Especialidade, Profissional, ProfissionalClinica):
    admin.site.register(modelo)


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ('id', 'paciente', 'especialidade', 'profissional_clinica', 'data_hora', 'status')
    list_filter = ('status', 'especialidade')
