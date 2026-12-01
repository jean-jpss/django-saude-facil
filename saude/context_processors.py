"""Navegacao compartilhada pelo grupo, igual ao menu do front (src/componentes/Layout.tsx).

Cada integrante registra sua tela em urls.py com o nome de rota abaixo e ela passa a
funcionar no menu automaticamente. Telas ainda sem rota aparecem desativadas.
"""
from django.urls import NoReverseMatch, reverse

# nome da rota, rotulo, icone, aparece na barra inferior do celular
TELAS = [
    ('inicio', 'Início', 'inicio', True),
    ('agendar', 'Marcar', 'calendarioMais', True),
    ('minhas_consultas', 'Consultas', 'consultas', True),
    ('rede_clinicas', 'Clínicas', 'clinica', False),   # no celular, acessada pelo Início
    ('perfil', 'Perfil', 'usuario', True),
]


def navegacao(request):
    itens = []
    atual = request.resolver_match.url_name if request.resolver_match else ''
    for nome, rotulo, icone, na_barra in TELAS:
        try:
            url = reverse(nome)
        except NoReverseMatch:
            url = None
        itens.append({'rotulo': rotulo, 'icone': icone, 'url': url, 'ativo': nome == atual, 'na_barra': na_barra})
    return {'menu_itens': itens}
