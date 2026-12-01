# Saúde Fácil (Django) - Tela inicial

Projeto Integrador "Saúde na Palma da Mão" | Turma 185 | 2026.2 | Equipe Os Dominus
Tela do Jean Phillip.

## Como rodar
```
pip install -r requirements.txt
python manage.py migrate
python manage.py popular_banco        # dados FICTÍCIOS de demonstração
python manage.py runserver
```
Abrir http://127.0.0.1:8000/ . Para ver os dados no banco: `python manage.py createsuperuser` e abrir /admin/.
Para usar PostgreSQL: definir DB_ENGINE=postgres, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT.
Pacientes de demonstração (seletor no fim da página ou `?paciente=<id>`): Maria (2 consultas, uma confirmada), Antônio (5 consultas, limite atingido) e Rosa (nenhuma consulta).

## Entrega individual
**Tela:** Início (tela inicial do paciente). **Responsável:** Jean Phillip.
**Funcionalidade:** mostrar ao paciente a saudação do dia, os caminhos principais (marcar consulta e descobrir a especialidade), a próxima consulta com os dados para ir até lá (como chegar e lembrete no calendário) e atalhos para as demais telas.

**Implementação:** a rota `/` (saude/urls.py, nome `inicio`) chama a view `inicio` (saude/views.py), que consulta o banco pelos models e envia os dados ao template `inicio.html`.
Informações consultadas no banco:
- **Paciente e Usuário:** nome do paciente (saudação "Olá, Nome").
- **Agendamento:** as consultas do paciente com status AGENDADO ou CONFIRMADO e data futura, da mais próxima para a mais distante. A primeira vira a "ficha" da próxima consulta; o total alimenta "N marcadas de 5 possíveis", o link "Ver todas (N)" e o aviso de limite quando chega a 5 (regra v3, seção 2).
- **Profissional, Usuário, Clínica e Especialidade** (junções do agendamento): nome do profissional, especialidade, clínica e endereço completo, usado no link "Como chegar" (Google Maps) e no arquivo de lembrete.
- **Lembrete:** a rota `/consultas/<id>/lembrete.ics` gera um arquivo de calendário (RFC 5545) com alarmes na véspera e 2 horas antes, só para consultas do próprio paciente (outro paciente recebe 404, como a API).
Quando o paciente não tem consulta, a tela mostra o estado vazio. Esta tela só consulta o banco; os registros são criados por `popular_banco` e podem ser vistos no /admin/.

## Capturas de tela (pasta `evidencias/`)

**Celular, paciente com consultas (Maria)**

![Celular, Maria](evidencias/mobile-maria.png)

**Celular, limite de 5 consultas atingido (Antônio)**

![Celular, limite](evidencias/mobile-antonio-limite.png)

**Celular, sem consultas (Rosa)**

![Celular, estado vazio](evidencias/mobile-rosa-vazio.png)

**Computador, com menu lateral**

![Computador](evidencias/desktop-maria.png)

**Letra no tamanho muito grande**

![Letra muito grande](evidencias/mobile-letra-muito-grande.png)

**Dados no banco (admin, tabela de agendamentos)**

![Admin](evidencias/banco-agendamentos-admin.png)

## Conferência com o front (repositório laizalay/saude-facil-front, tela src/telas/paciente/Inicio.tsx)
Segue o front novo e o documento docs/DECISOES.md: cabeçalho com data e "Olá, Nome"; ações "Marcar consulta" e "Não sei qual médico procurar"; aviso de limite de 5 consultas; ficha da consulta com canhoto, hora grande, prazo relativo e selo Confirmada; botões Como chegar e Lembrete; atalhos com os mesmos textos; menu inferior de 4 itens no celular e menu lateral no computador; botão e seletor de tamanho da letra (3 níveis, guardado no aparelho); cores, fontes (Atkinson Hyperlegible e Nunito, servidas pelo próprio projeto, licença OFL) e tamanhos (base 18 px, nenhum texto abaixo de 16 px, alvos de toque de 44 px ou mais).
Não leva carteirinha, plano, carrosséis, "Dica de saúde" nem contadores extras, que o front removeu.
Dados no formato da API Node (repositório jean-jpss/saude-palma-mao-api): endereço "logradouro, número, bairro, cidade UF", registro "CRM-PE 10001", status AGENDADO, CONFIRMADO, CANCELADO e REALIZADO, fuso America/Recife.

## Estrutura (para o grupo reaproveitar)
- config/                      configurações e urls do projeto
- saude/models.py              modelos espelhando o schema do PI (usuario, paciente, clinica, especialidade, profissional, profissional_clinica, agendamento)
- saude/urls.py                uma rota por tela; cada integrante troca a linha da sua tela pela view real, mantendo o NOME da rota
- saude/views.py               view `inicio`, `lembrete` e a página provisória `em_desenvolvimento`
- saude/formatos.py            datas e textos no padrão do front (data por extenso, "daqui a 3 dias", plural, link do mapa)
- saude/context_processors.py  menu compartilhado (nomes de rota: inicio, agendar, minhas_consultas, rede_clinicas, perfil; mais guia nos atalhos)
- saude/templates/saude/       base.html (menu e tamanho da letra), inicio.html, _ficha.html (reutilizável), em_desenvolvimento.html
- saude/templatetags/          ícones e marca iguais aos do front
- saude/static/saude/          CSS, fontes e logotipo
- saude/management/commands/popular_banco.py  seed fictício

## Observações
- Dados fictícios. Os nomes de hospitais seguem o seed do PI apenas para realismo acadêmico, sem vínculo com as instituições.
- O paciente exibido vem de `?paciente=<id>` (ou do primeiro cadastrado) porque o login é de outra tela. Quando o login gravar `request.session['paciente_id']`, a view já o usa. O seletor de demonstração deve sair quando o login existir.
- As rotas de outras telas abrem uma página provisória até cada integrante entregar a sua.
- O banco do Django (SQLite por padrão) é separado do PostgreSQL da API Node. Aqui o Django lê as mesmas tabelas do schema do PI, mas em outro banco.
- Para o grupo: só deve existir uma cópia da estrutura Django. Sugestão: uma pessoa publica esta base (models, migrations, base.html) e os demais adicionam apenas sua rota, view e template, para evitar conflito em models.py e nas migrações.
