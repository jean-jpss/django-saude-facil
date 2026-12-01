"""Formatacao de datas e textos, no mesmo padrao do front (src/utils/datas.ts e formatos.ts).

Todas as datas sao exibidas no fuso das clinicas, America/Recife (settings.TIME_ZONE).
"""
from urllib.parse import quote

from django.utils import timezone

DIAS = ['domingo', 'segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira', 'sábado']
DIAS_CURTOS = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb']
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro',
         'outubro', 'novembro', 'dezembro']
MESES_CURTOS = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']


def _indice_semana(d):
    return d.isoweekday() % 7  # domingo = 0


def partes(instante):
    """Partes de um instante no fuso do Recife."""
    local = timezone.localtime(instante)
    s = _indice_semana(local)
    return {
        'dia': local.day, 'mes': local.month, 'ano': local.year,
        'dia_semana': DIAS[s], 'dia_semana_curto': DIAS_CURTOS[s],
        'mes_nome': MESES[local.month - 1], 'mes_curto': MESES_CURTOS[local.month - 1],
        'hora': local.strftime('%H:%M'), 'data': local.date(),
    }


def data_por_extenso(dia, com_ano=False):
    """'quinta-feira, 3 de dezembro' (aceita date)."""
    s = _indice_semana(dia)
    texto = f'{DIAS[s]}, {dia.day} de {MESES[dia.month - 1]}'
    return texto + (f' de {dia.year}' if com_ano else '')


def quando_relativo(instante):
    """'hoje', 'amanhã', 'daqui a 5 dias' ou vazio quando ja passou."""
    diferenca = (partes(instante)['data'] - timezone.localdate()).days
    if diferenca == 0:
        return 'hoje'
    if diferenca == 1:
        return 'amanhã'
    if diferenca > 1:
        return f'daqui a {diferenca} dias'
    return ''


def plural(n, singular, plural_texto):
    return f'{n} {singular if n == 1 else plural_texto}'


def url_mapa(endereco):
    """Link do Google Maps que busca o endereco (mesma URL do front, sem chave de API)."""
    return 'https://www.google.com/maps/search/?api=1&query=' + quote(endereco, safe="-_.!~*'()")
