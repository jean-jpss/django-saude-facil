"""Icones e marca do Saude Fácil (mesmos desenhos do front, src/componentes/Icone.tsx)."""
from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

CAMINHOS = {
    'inicio': 'M3 10.5 12 3l9 7.5M5 9v11h5v-6h4v6h5V9',
    'calendario': 'M4 6h16v14H4zM4 10h16M8 3v4M16 3v4',
    'calendarioMais': 'M4 6h16v14H4zM4 10h16M8 3v4M16 3v4M12 13v5M9.5 15.5h5',
    'consultas': 'M8 4h8v3H8zM6 5.5H5v15h14v-15h-1M8.5 12h7M8.5 16h5',
    'usuario': 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5',
    'clinica': 'M4 21V7l8-4 8 4v14M2 21h20M10 21v-5h4v5M12 8v4M10 10h4',
    'mapa': 'M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21zM12 12a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z',
    'sino': 'M6 16V11a6 6 0 1 1 12 0v5l2 2H4zM10 21h4',
    'avancar': 'M9 5l7 7-7 7',
    'check': 'M4.5 12.5l5 5L19.5 7',
    'fechar': 'M6 6l12 12M18 6 6 18',
    'alerta': 'M12 3 2 20h20L12 3zM12 10v4M12 17v.5',
    'info': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v6M12 7.5v.5',
    'estetoscopio': 'M6 3v6a5 5 0 0 0 10 0V3M6 3H4M16 3h2M11 14v2a5 5 0 0 0 10 0v-2M21 14a2 2 0 1 0-4 0 2 2 0 0 0 4 0z',
    'letra': 'M3 19l5-13 5 13M5 14.5h6M15 19l3-8 3 8M16 16.5h4',
    'duvida': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7v.5M12 17v.5',
}


@register.simple_tag
def icone(nome, tamanho='24', espessura='2', classe=''):
    caminho = CAMINHOS.get(nome, CAMINHOS['info'])
    return format_html(
        '<svg width="{t}" height="{t}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{e}" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" class="ico {c}"><path d="{p}"/></svg>',
        t=tamanho, e=espessura, c=classe, p=caminho)


@register.simple_tag
def marca(tamanho='40', fundo=True):
    rect = '<rect width="48" height="48" rx="12" fill="#fff"/>' if fundo else ''
    return mark_safe(
        f'<svg width="{tamanho}" height="{tamanho}" viewBox="0 0 48 48" aria-hidden="true" class="ico">{rect}'
        '<circle cx="15" cy="12" r="3.2" fill="#2EC4B6"/><circle cx="24" cy="9" r="3.2" fill="#1FA79A"/>'
        '<circle cx="33" cy="12" r="3.2" fill="#2EC4B6"/>'
        '<path d="M24 40C11 31 8 24 8 19.5 8 15.5 11 13.5 14 14.5c2.2.7 3.9 2.3 5 3.8L24 16l5-1.7c1.1-1.5 2.8-3.1 5-3.8 '
        '3-1 6 1 6 5 0 4.5-3 11.5-16 24.5z" fill="#2EC4B6"/>'
        '<rect x="21" y="20" width="6" height="14" rx="1.5" fill="#fff"/>'
        '<rect x="17" y="24" width="14" height="6" rx="1.5" fill="#fff"/></svg>')
