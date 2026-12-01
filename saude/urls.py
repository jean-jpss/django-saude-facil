from django.urls import path

from . import views

# Cada integrante troca a linha da sua tela pela view real, mantendo o NOME da rota
# (o menu e os atalhos do Inicio usam esses nomes, ver context_processors.py).
# Enquanto isso, a rota abre uma pagina provisoria "em desenvolvimento".
def provisoria(caminho, nome, titulo, responsavel=''):
    return path(caminho, views.em_desenvolvimento, {'titulo': titulo, 'responsavel': responsavel}, name=nome)


urlpatterns = [
    path('', views.inicio, name='inicio'),                                       # Tela inicial (Jean)
    path('consultas/<int:pk>/lembrete.ics', views.lembrete, name='lembrete'),    # botao Lembrete do Inicio

    provisoria('rede/', 'rede_clinicas', 'Rede de clínicas', 'Laiza'),
    provisoria('agendar/', 'agendar', 'Marcar consulta'),
    provisoria('consultas/', 'minhas_consultas', 'Minhas consultas'),
    provisoria('guia/', 'guia', 'Não sei qual médico procurar'),
    provisoria('perfil/', 'perfil', 'Meus dados'),
]
