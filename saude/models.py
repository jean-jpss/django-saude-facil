"""Modelos do PI Saude Facil (subconjunto da 1a entrega).

Espelham as tabelas do arquivo PI_SAUDE_.sql: usuario, paciente, clinica,
especialidade, profissional, profissional_clinica e agendamento.
Os nomes dos campos seguem o schema do PI para facilitar a comparacao.
"""
from django.db import models

# Regras de negocio v3 (secao 2): limite de consultas futuras ativas por paciente.
LIMITE_CONSULTAS = 5


class Usuario(models.Model):
    class Tipo(models.TextChoices):
        PACIENTE = 'PACIENTE', 'Paciente'
        PROFISSIONAL = 'PROFISSIONAL', 'Profissional'
        ADMINISTRADOR = 'ADMINISTRADOR', 'Administrador'

    nome = models.CharField(max_length=160)
    email = models.EmailField(max_length=160, unique=True)
    senha_hash = models.CharField(max_length=255)
    telefone = models.CharField(max_length=20, blank=True)
    tipo_usuario = models.CharField(max_length=15, choices=Tipo.choices)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'usuario'

    def __str__(self):
        return self.nome


class Paciente(models.Model):
    usuario = models.OneToOneField(Usuario, on_delete=models.PROTECT, related_name='paciente')
    cpf = models.CharField(max_length=11, unique=True)
    data_nascimento = models.DateField()
    sexo = models.CharField(max_length=20, blank=True)

    class Meta:
        db_table = 'paciente'

    def __str__(self):
        return self.usuario.nome

    @property
    def primeiro_nome(self):
        return self.usuario.nome.split()[0]

    @property
    def iniciais(self):
        partes = self.usuario.nome.split()
        return (partes[0][0] + partes[-1][0]).upper()


class Especialidade(models.Model):
    nome = models.CharField(max_length=120, unique=True)
    descricao = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        db_table = 'especialidade'
        ordering = ['nome']
        verbose_name_plural = 'especialidades'

    def __str__(self):
        return self.nome


class Clinica(models.Model):
    nome = models.CharField(max_length=160)
    cnpj = models.CharField(max_length=14, unique=True)
    telefone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(max_length=160, blank=True)
    logradouro = models.CharField(max_length=160, blank=True)
    numero = models.CharField(max_length=20, blank=True)
    bairro = models.CharField(max_length=80, blank=True)
    cidade = models.CharField(max_length=80, default='Recife')
    uf = models.CharField(max_length=2, default='PE')
    cep = models.CharField(max_length=8, blank=True)
    horario_funcionamento = models.CharField(max_length=120, blank=True)
    ativo = models.BooleanField(default=True)
    especialidades = models.ManyToManyField(
        Especialidade, db_table='clinica_especialidade', related_name='clinicas', blank=True)

    class Meta:
        db_table = 'clinica'
        ordering = ['nome']

    def __str__(self):
        return self.nome

    @property
    def endereco_completo(self):
        # Mesmo formato que a API Node entrega em "endereco" (apresentadores.js).
        return f'{self.logradouro}, {self.numero}, {self.bairro}, {self.cidade} {self.uf}'


class Profissional(models.Model):
    usuario = models.OneToOneField(Usuario, on_delete=models.PROTECT, related_name='profissional')
    cpf = models.CharField(max_length=11, unique=True)
    conselho = models.CharField(max_length=20, default='CRM')
    registro_profissional = models.CharField(max_length=30)
    uf_registro = models.CharField(max_length=2, default='PE')
    ativo = models.BooleanField(default=True)
    especialidades = models.ManyToManyField(
        Especialidade, db_table='profissional_especialidade', related_name='profissionais')

    class Meta:
        db_table = 'profissional'
        verbose_name_plural = 'profissionais'

    def __str__(self):
        return self.usuario.nome

    @property
    def registro(self):
        # Ex.: CRM-PE 10001 (mesmo formato da API).
        return f'{self.conselho}-{self.uf_registro} {self.registro_profissional}'


class ProfissionalClinica(models.Model):
    """Vinculo de atuacao: e ele, e nao o profissional isolado, que recebe agendamentos."""
    profissional = models.ForeignKey(Profissional, on_delete=models.PROTECT, related_name='vinculos')
    clinica = models.ForeignKey(Clinica, on_delete=models.PROTECT, related_name='vinculos')
    ativo = models.BooleanField(default=True)

    class Meta:
        db_table = 'profissional_clinica'
        constraints = [models.UniqueConstraint(fields=['profissional', 'clinica'], name='uq_prof_clinica')]

    def __str__(self):
        return f'{self.profissional} em {self.clinica}'


class Agendamento(models.Model):
    class Status(models.TextChoices):
        AGENDADO = 'AGENDADO', 'Agendado'
        CONFIRMADO = 'CONFIRMADO', 'Confirmado'
        CANCELADO = 'CANCELADO', 'Cancelado'
        REALIZADO = 'REALIZADO', 'Realizado'

    ATIVOS = (Status.AGENDADO, Status.CONFIRMADO)

    paciente = models.ForeignKey(Paciente, on_delete=models.PROTECT, related_name='agendamentos')
    profissional_clinica = models.ForeignKey(ProfissionalClinica, on_delete=models.PROTECT, related_name='agendamentos')
    especialidade = models.ForeignKey(Especialidade, on_delete=models.PROTECT, related_name='agendamentos')
    data_hora = models.DateTimeField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.AGENDADO)
    observacao = models.TextField(blank=True)
    cancelado_em = models.DateTimeField(null=True, blank=True)
    motivo_cancelamento = models.CharField(max_length=255, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'agendamento'
        ordering = ['data_hora']
        constraints = [
            # Mesma regra do PI: um horario de um profissional nao pode ter dois agendamentos ativos.
            models.UniqueConstraint(
                fields=['profissional_clinica', 'data_hora'],
                condition=~models.Q(status='CANCELADO'),
                name='uq_agendamento_slot'),
        ]

    def __str__(self):
        return f'{self.paciente} - {self.data_hora:%d/%m/%Y %H:%M}'
