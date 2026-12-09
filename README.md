# API de Reserva de Salas

API para reservar salas e laboratórios por horário. Feita com FastAPI + SQLAlchemy.

## Estrutura do projeto

```text
project-api/
├── app/
│   ├── main.py                  # Semana 15 – criação da API e registro das rotas
│   ├── database.py              # Semana 15 – configuração do banco de dados
│   ├── seed.py                  # Semana 16 – administrador inicial e salas de exemplo
│   ├── core/
│   │   ├── config.py            # Semana 15 – configurações e variáveis de ambiente
│   │   ├── errors.py            # Semana 16 – tratamento de respostas e erros
│   │   ├── security.py          # Semana 17 – hash de senhas (bcrypt) e tokens JWT
│   │   └── deps.py              # Semana 17 – autenticação/autorização | Semana 18 – permissão de cancelamento
│   ├── models/
│   │   ├── user.py              # Semana 16 – modelo de usuário
│   │   ├── room.py              # Semana 16 – modelo de sala e relacionamentos
│   │   └── reservation.py       # Semana 16 – modelo de reserva e relacionamentos
│   ├── schemas/
│   │   ├── room.py              # Semana 16 – validação dos dados de salas
│   │   ├── user.py              # Semana 17 – validação de cadastro e login
│   │   └── reservation.py       # Semana 18 – validação de datas e horários
│   ├── static/
│   │   └── demo.html            # Semana 18 – página de demonstração das respostas da API
│   └── routers/
│       ├── demo.py              # Semana 18 – rota /demo da página de demonstração
│       ├── health.py            # Semana 15 – rota inicial da API
│       ├── rooms.py             # Semana 16 – CRUD de salas
│       ├── auth.py              # Semana 17 – cadastro de usuários e login
│       └── reservations.py      # Semana 18 – cadastro, consulta, cancelamento e conflito de reservas
├── alembic/
│   └── versions/                # Semana 16 – migrations do banco
├── alembic.ini                  # Semana 16 – configuração das migrations
├── docs/
│   └── postman_collection.json  # Semana 18 – exemplos de requisições (Postman/Insomnia)
├── tests/
│   ├── conftest.py              # Semanas 15 a 18 – configuração dos testes
│   ├── test_health.py           # Semana 15 – testes da estrutura inicial
│   ├── test_rooms.py            # Semana 16 – testes do CRUD de salas
│   ├── test_auth.py             # Semana 17 – testes de cadastro, login e JWT
│   ├── test_senhas.py           # Semana 17 – testes do hash de senhas
│   ├── test_demo.py             # Semana 18 – teste da página de demonstração
│   └── test_reservations.py     # Semana 18 – testes de reservas, conflitos e cancelamento
├── .env.example                 # Semana 15 – modelo das variáveis de ambiente
├── .gitignore                   # Semana 15 – configuração do repositório
├── requirements.txt             # Semana 15 – dependências do projeto
└── README.md                    # Semana 15 – documentação
```

## Rodando

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```

O `alembic upgrade head` cria as tabelas no banco e o `python -m app.seed` cria o admin inicial e as salas de exemplo (veja mais abaixo). Depois é só abrir http://127.0.0.1:8000/docs

No `.env`, troque o `SECRET_KEY` por uma chave grande. Dá pra gerar uma com:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## Exemplos de requisições (Postman/Insomnia)

A coleção `docs/postman_collection.json` tem exemplos de todas as rotas, inclusive os casos de erro (401, 403, 404, 409 e 422).

1. Deixe a API rodando (veja "Rodando"), com as migrations e o seed já executados.
2. No Postman, clique em **Import** e escolha `docs/postman_collection.json`. No Insomnia, use **Import** no menu.
3. Execute as pastas em ordem, de **1. Health** até **5. Limpeza**, ou rode a coleção inteira com o **Collection Runner**.

No Postman, os tokens JWT e os ids são guardados em variáveis automaticamente (`token_user`, `token_admin`, `room_id`, `reservation_id`). As datas das reservas são calculadas para o dia seguinte, então os exemplos não ficam no passado.

As variáveis `admin_email` e `admin_password` da coleção seguem o `.env.example`. Se você mudou o admin no `.env`, ajuste esses valores nas variáveis da coleção.

No Insomnia as requisições são importadas, mas os scripts de teste do Postman não rodam. Lá é preciso copiar o token manualmente de `/login` para as requisições protegidas. Para a sequência completa e automática, use o Postman.

## Demonstração ao vivo

Com a API rodando, abra http://127.0.0.1:8000/demo. A página tem um botão para cada cenário (sucesso e erros 401, 403, 404, 409 e 422), faz a requisição de verdade e mostra o status e o JSON da resposta. O botão **Rodar tudo** executa todos em sequência e mostra quantos vieram como esperado.

Precisa do admin criado pelo `python -m app.seed`. Se o e-mail ou a senha do admin forem diferentes dos do `.env.example`, ajuste no painel da página. Cada execução cria um usuário e uma sala de demonstração no banco.

## Testes

```bash
pytest
```

## Migrations

Para aplicar as migrations existentes, use `alembic upgrade head`. Para criar uma nova depois de alterar os modelos:

```bash
alembic revision --autogenerate -m "mensagem"
alembic upgrade head
```

## Admin inicial

Depois de rodar as migrations, crie o admin e as salas de exemplo (já faz parte da sequência de "Rodando"):

```bash
python -m app.seed
```

O email e a senha do admin vêm de `ADMIN_EMAIL` e `ADMIN_PASSWORD` no `.env`. Rodar de novo não duplica nada.

## Cancelamento de reservas

`DELETE /api/reservations/{id}` exige login.

- O dono pode cancelar a própria reserva enquanto ela não começou.
- O admin pode cancelar qualquer reserva, a qualquer momento.
- Qualquer outro caso devolve 403. Reserva inexistente devolve 404.
