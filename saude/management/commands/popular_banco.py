"""Carrega dados FICTICIOS de demonstracao para a tela inicial.

Uso:  python manage.py popular_banco
Apaga e recria os dados da app 'saude'. Use apenas em ambiente de desenvolvimento.

Tres pacientes mostram os tres estados da tela inicial:
  1. Maria Jose da Silva: 2 consultas futuras (uma confirmada), com historico.
  2. Antonio Ferreira Santos: 5 consultas futuras (limite do paciente atingido).
  3. Rosa Maria de Lima: nenhuma consulta (estado vazio).

AVISO: os nomes de hospitais sao os mesmos do seed do PI e servem apenas para
dar realismo a demonstracao academica. Nao ha vinculo com essas instituicoes.
CPF, CNPJ, telefones, e-mails e numeros de endereco sao ficticios.
"""
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from saude.models import (Agendamento, Clinica, Especialidade, Paciente, Profissional,
                          ProfissionalClinica, Usuario)

ESPECIALIDADES = [
    ('Clínica Geral', 'Primeira avaliação para qualquer problema de saúde. Se precisar, encaminha para outro especialista.'),
    ('Cardiologia', 'Cuida do coração e da pressão alta.'),
    ('Ortopedia', 'Cuida de ossos, juntas e músculos. Dores nas costas, joelho, ombro e fraturas.'),
    ('Dermatologia', 'Cuida da pele, do cabelo e das unhas.'),
    ('Oftalmologia', 'Cuida dos olhos e da visão.'),
    ('Geriatria', 'Cuida da saúde da pessoa idosa de forma geral.'),
]

# nome, cnpj, telefone, email, logradouro, numero, bairro, cep, horario, especialidades
CLINICAS = [
    ('Hospital Português', '11111111000111', '8130000001', 'contato@exemplo-portugues.test',
     'Avenida Portugal', '100', 'Paissandu', '52010010', 'Segunda a sexta, 7h às 19h',
     ['Clínica Geral', 'Cardiologia', 'Ortopedia', 'Geriatria']),
    ('Hospital Esperança Recife', '22222222000122', '8130000002', 'contato@exemplo-esperanca.test',
     'Rua Antônio Gomes', '200', 'Ilha do Leite', '50070520', 'Segunda a sexta, 7h às 18h',
     ['Clínica Geral', 'Dermatologia', 'Oftalmologia']),
    ('Hospital Unimed Recife', '33333333000133', '8130000003', 'contato@exemplo-unimed.test',
     'Avenida Engenheiro Sul', '300', 'Derby', '52011000', 'Segunda a sábado, 7h às 17h',
     ['Clínica Geral', 'Ortopedia', 'Geriatria']),
]

# nome, cpf (ficticio), registro, especialidades, clinicas
PROFISSIONAIS = [
    ('Ana Beatriz Carvalho', '52998224725', '10001', ['Cardiologia', 'Clínica Geral'], ['Hospital Português', 'Hospital Unimed Recife']),
    ('Carlos Henrique Lima', '15350946056', '10002', ['Ortopedia'], ['Hospital Português']),
    ('Fernanda Souza Rego', '71428793860', '10003', ['Dermatologia', 'Clínica Geral'], ['Hospital Esperança Recife']),
    ('Rafael Moreira Alves', '29537995500', '10004', ['Oftalmologia'], ['Hospital Esperança Recife']),
    ('Marcos Vinícius Dantas', '63017285077', '10006', ['Geriatria'], ['Hospital Unimed Recife', 'Hospital Português']),
]

# nome, cpf (ficticio, valido pelo digito), nascimento
PACIENTES = [
    ('Maria José da Silva', '52998224725', date(1957, 3, 14)),
    ('Antônio Ferreira Santos', '11144477735', date(1952, 8, 2)),
    ('Rosa Maria de Lima', '39053344705', date(1960, 11, 23)),
]


class Command(BaseCommand):
    help = 'Carrega dados ficticios de demonstracao (apaga os dados anteriores da app saude).'

    @transaction.atomic
    def handle(self, *args, **opts):
        for modelo in (Agendamento, ProfissionalClinica, Profissional, Paciente, Usuario, Clinica, Especialidade):
            modelo.objects.all().delete()

        esp = {n: Especialidade.objects.create(nome=n, descricao=d) for n, d in ESPECIALIDADES}
        cli = {}
        for nome, cnpj, tel, email, logr, num, bairro, cep, horario, lista in CLINICAS:
            c = Clinica.objects.create(nome=nome, cnpj=cnpj, telefone=tel, email=email, logradouro=logr,
                                       numero=num, bairro=bairro, cep=cep, horario_funcionamento=horario)
            c.especialidades.set([esp[n] for n in lista])
            cli[nome] = c

        vinculos = {}
        for i, (nome, cpf, reg, esps, clins) in enumerate(PROFISSIONAIS, start=1):
            u = Usuario.objects.create(nome=nome, email=f'prof{i}@exemplo.test', senha_hash='x',
                                       tipo_usuario=Usuario.Tipo.PROFISSIONAL)
            p = Profissional.objects.create(usuario=u, cpf=cpf, registro_profissional=reg)
            p.especialidades.set([esp[n] for n in esps])
            for nc in clins:
                vinculos[(nome.split()[0], nc)] = ProfissionalClinica.objects.create(profissional=p, clinica=cli[nc])

        pacs = []
        for i, (nome, cpf, nasc) in enumerate(PACIENTES, start=1):
            u = Usuario.objects.create(nome=nome, email=f'paciente{i}@exemplo.test', senha_hash='x',
                                       tipo_usuario=Usuario.Tipo.PACIENTE)
            pacs.append(Paciente.objects.create(usuario=u, cpf=cpf, data_nascimento=nasc))

        base = timezone.localtime().replace(minute=0, second=0, microsecond=0)

        def quando(dias, hora, minuto=0):
            """Data relativa a hoje, no fuso do Recife, passando fins de semana para segunda-feira."""
            d = base + timedelta(days=dias)
            while d.weekday() >= 5:
                d += timedelta(days=1)
            return d.replace(hour=hora, minute=minuto)

        A = Agendamento.Status
        V = lambda prof, clin: vinculos[(prof, clin)]
        PT, ES, UN = 'Hospital Português', 'Hospital Esperança Recife', 'Hospital Unimed Recife'
        dados = [
            # Maria Jose: 2 futuras (uma confirmada), 2 realizadas, 1 cancelada
            (0, V('Ana', PT), 'Cardiologia', quando(3, 9), A.CONFIRMADO),
            (0, V('Fernanda', ES), 'Dermatologia', quando(11, 14, 30), A.AGENDADO),
            (0, V('Carlos', PT), 'Ortopedia', quando(-20, 10), A.REALIZADO),
            (0, V('Rafael', ES), 'Oftalmologia', quando(-45, 15), A.REALIZADO),
            (0, V('Marcos', UN), 'Geriatria', quando(-10, 9), A.CANCELADO),
            # Antonio: 5 futuras (limite)
            (1, V('Marcos', PT), 'Geriatria', quando(2, 9), A.AGENDADO),
            (1, V('Ana', UN), 'Clínica Geral', quando(4, 10, 30), A.AGENDADO),
            (1, V('Carlos', PT), 'Ortopedia', quando(7, 14), A.AGENDADO),
            (1, V('Fernanda', ES), 'Dermatologia', quando(9, 8, 30), A.CONFIRMADO),
            (1, V('Rafael', ES), 'Oftalmologia', quando(14, 15, 30), A.AGENDADO),
            # Rosa: nenhuma (estado vazio)
        ]
        for i, vinc, nome_esp, dh, st in dados:
            Agendamento.objects.create(
                paciente=pacs[i], profissional_clinica=vinc, especialidade=esp[nome_esp], data_hora=dh, status=st,
                cancelado_em=(dh - timedelta(days=2)) if st == A.CANCELADO else None,
                motivo_cancelamento='Imprevisto' if st == A.CANCELADO else '')

        self.stdout.write(self.style.SUCCESS(
            f'Banco populado: {Especialidade.objects.count()} especialidades, {Clinica.objects.count()} clínicas, '
            f'{Profissional.objects.count()} profissionais, {Paciente.objects.count()} pacientes, '
            f'{Agendamento.objects.count()} agendamentos.'))
