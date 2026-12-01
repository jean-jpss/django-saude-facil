from datetime import timedelta, timezone as dt_timezone

from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from . import formatos
from .models import LIMITE_CONSULTAS, Agendamento, Paciente

SELECT_AGENDAMENTO = ('especialidade', 'profissional_clinica__clinica',
                      'profissional_clinica__profissional__usuario')


def _paciente_atual(request):
    """Define o paciente exibido na tela.

    Enquanto a tela de login (de outro integrante) nao grava o paciente na
    sessao, usamos ?paciente=<id> para demonstrar e, na falta dele, o primeiro
    paciente cadastrado. Quando o login existir, basta ele gravar
    request.session['paciente_id'].
    """
    pid = request.GET.get('paciente')
    if pid and pid.isdigit():
        request.session['paciente_id'] = int(pid)
    pid = request.session.get('paciente_id')
    qs = Paciente.objects.select_related('usuario')
    if pid:
        paciente = qs.filter(pk=pid).first()
        if paciente:
            return paciente
    return qs.order_by('pk').first()


def _ficha(ag):
    """Dados da consulta no formato usado pela 'ficha' (componente Ficha.tsx do front)."""
    p = formatos.partes(ag.data_hora)
    vinculo = ag.profissional_clinica
    clinica = vinculo.clinica
    return {
        'id': ag.pk,
        'partes': p,
        'relativo': formatos.quando_relativo(ag.data_hora),
        'status': ag.status,
        'confirmada': ag.status == Agendamento.Status.CONFIRMADO,
        'especialidade': ag.especialidade.nome,
        'profissional': vinculo.profissional.usuario.nome,
        'clinica': clinica.nome,
        'endereco': clinica.endereco_completo,
        'mapa': formatos.url_mapa(f'{clinica.nome}, {clinica.endereco_completo}'),
    }


def inicio(request):
    """Tela inicial do paciente (Inicio.tsx do front novo)."""
    paciente = _paciente_atual(request)
    contexto = {
        'paciente': paciente,
        'todos_pacientes': Paciente.objects.select_related('usuario').order_by('pk'),
        'hoje_extenso': formatos.data_por_extenso(timezone.localdate()).capitalize(),
        'limite': LIMITE_CONSULTAS,
    }

    if paciente:
        # Consultas "proximas": ativas (AGENDADO ou CONFIRMADO) e no futuro, da mais cedo para a mais tarde.
        proximas = list(
            Agendamento.objects
            .filter(paciente=paciente, status__in=Agendamento.ATIVOS, data_hora__gt=timezone.now())
            .select_related(*SELECT_AGENDAMENTO)
            .order_by('data_hora'))
        total = len(proximas)
        contexto.update({
            'primeiro_nome': paciente.primeiro_nome,
            'proxima': _ficha(proximas[0]) if proximas else None,
            'qtd_proximas': total,
            'no_limite': total >= LIMITE_CONSULTAS,
            'texto_consultas': f'{formatos.plural(total, "marcada", "marcadas")} de {LIMITE_CONSULTAS} possíveis',
        })

    return render(request, 'saude/inicio.html', contexto)


def _dobrar(linha):
    """Dobra linhas longas do .ics (RFC 5545, 75 octetos)."""
    bruto = linha.encode('utf-8')
    if len(bruto) <= 75:
        return linha
    partes, atual = [], b''
    for ch in linha:
        b = ch.encode('utf-8')
        limite = 75 if not partes else 74
        if len(atual) + len(b) > limite:
            partes.append(atual)
            atual = b
        else:
            atual += b
    partes.append(atual)
    return '\r\n '.join(p.decode('utf-8') for p in partes)


def _escapar(texto):
    barra = chr(92)
    return (texto.replace(barra, barra * 2).replace(';', barra + ';')
            .replace(',', barra + ',').replace('\n', barra + 'n'))


def lembrete(request, pk):
    """Arquivo de calendario (.ics) da consulta, com alarmes na vespera e 2 horas antes.

    Mesmo conteudo do botao 'Lembrete' do front (src/utils/acoes.ts). Consulta de
    outro paciente devolve 404, como a API.
    """
    paciente = _paciente_atual(request)
    ag = get_object_or_404(Agendamento.objects.select_related(*SELECT_AGENDAMENTO), pk=pk, paciente=paciente)
    f = _ficha(ag)
    p = f['partes']
    inicio_utc = ag.data_hora.astimezone(dt_timezone.utc)
    fim_utc = inicio_utc + timedelta(minutes=30)  # duracao padrao das janelas
    fmt = '%Y%m%dT%H%M%SZ'
    descricao = '\n'.join([
        f'Consulta de {f["especialidade"]} marcada pelo Saúde Fácil',
        f'{p["dia_semana"]}, {p["dia"]} de {p["mes_nome"]} de {p["ano"]}, às {p["hora"]}',
        f'Com {f["profissional"]}',
        f'{f["clinica"]}: {f["endereco"]}',
        'Chegue 15 minutos antes e leve um documento com foto.',
    ])
    linhas = [
        'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Saude Facil//Agendamento//PT-BR',
        'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'BEGIN:VEVENT',
        f'UID:consulta-{ag.pk}@saude-facil',
        f'DTSTAMP:{timezone.now().astimezone(dt_timezone.utc).strftime(fmt)}',
        f'DTSTART:{inicio_utc.strftime(fmt)}', f'DTEND:{fim_utc.strftime(fmt)}',
        f'SUMMARY:{_escapar("Consulta de " + f["especialidade"])}',
        f'LOCATION:{_escapar(f["clinica"] + ", " + f["endereco"])}',
        f'DESCRIPTION:{_escapar(descricao)}',
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:Consulta amanhã', 'TRIGGER:-P1D', 'END:VALARM',
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:Consulta daqui a 2 horas', 'TRIGGER:-PT2H', 'END:VALARM',
        'END:VEVENT', 'END:VCALENDAR',
    ]
    resposta = HttpResponse('\r\n'.join(_dobrar(l) for l in linhas) + '\r\n', content_type='text/calendar; charset=utf-8')
    resposta['Content-Disposition'] = f'attachment; filename="consulta-{ag.pk}.ics"'
    return resposta


def em_desenvolvimento(request, titulo, responsavel=''):
    """Pagina provisoria das telas que outros integrantes ainda vao entregar.

    Mantem o menu e os atalhos do Inicio navegaveis. Quando a tela real existir,
    basta trocar a linha correspondente em urls.py pela view dela.
    """
    return render(request, 'saude/em_desenvolvimento.html', {
        'titulo': titulo, 'responsavel': responsavel, 'paciente': _paciente_atual(request)})
