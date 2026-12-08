# pytest-testing-strategy — a pirâmide de testes aplicada

Projeto pequeno e real (regra de **preço e cupom** do `loja_01`) usado para demonstrar
uma **estratégia de testes completa**: unitário, integração, contrato e E2E, com fixtures,
marcadores e gate de cobertura no CI.

![CI](https://github.com/MarianaDuartePenha/pytest-testing-strategy/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12-blue)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

## O problema

"Tem testes" não diz nada. O que importa é **o que** é testado em cada camada, o que é
mockado (e o que não é), e como um bug de dinheiro é impedido de voltar. Cupom aplicado
duas vezes é um bug clássico: o teste feliz passa, o de concorrência falta.

## A solução

A regra vive em `domain/pricing.py` (puro, sem I/O) e é testada com `parametrize` e
casos de borda. O caso de uso é testado com fakes. O repositório SQLite é testado de
verdade. O contrato OpenAPI é validado contra a resposta real. Um E2E percorre o fluxo
HTTP. Cada camada tem um marcador (`-m unit`, `-m integration`, `-m contract`, `-m e2e`).

## Regra de negócio

- Cupom percentual (1–100%), com valor mínimo e validade.
- Desconto = `subtotal × percent // 100` (piso), nunca maior que o subtotal.
- Frete grátis a partir de R$ 200,00 (20.000 centavos); abaixo, R$ 19,90.
- Total = subtotal − desconto + frete.
- Cupom expirado/inativo/mínimo não atingido → erro de domínio tipado.

## Pirâmide

```
        e2e (6)          fluxo HTTP real, relógio fake
      contract (3)       OpenAPI × resposta real
    integration (4)      repositório SQLite + tentativa de SQL injection
  unit (28)              domínio puro + caso de uso com fakes
─────────────────────────────────────────────────────────────
41 testes · 90,73% de cobertura · gate 85%
```

## Arquitetura

```
src/testing_strategy/
  domain/            Coupon, Quote, quote_order, erros (puro)
  application/       QuoteOrder, portas (CouponRepository, Clock)
  infrastructure/    InMemory + SQLite, SystemClock
  interfaces/        FastAPI (POST /quotes, GET /health)
  main.py            composition root com cupons de demonstração
tests/
  unit/ integration/ contract/ e2e/ + conftest.py
```

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"

pytest                    # tudo + cobertura
pytest -m unit            # só domínio/caso de uso (rápido)
pytest -m integration     # repositório SQLite
pytest -m contract        # contrato OpenAPI
pytest -m e2e             # HTTP ponta a ponta
uvicorn testing_strategy.main:app --reload
```

Exemplo:

```bash
curl -X POST http://127.0.0.1:8000/quotes ^
  -H "Content-Type: application/json" ^
  -d "{\"subtotal_cents\": 25000, \"coupon_code\": \"BEMVINDA10\"}"
```

## Testes: o que é mockado e o que não é

| Camada | Mocka? | Por quê |
|---|---|---|
| unit (domínio) | nada | função pura, determinística |
| unit (caso de uso) | repositório e clock | isola a orquestração |
| integration | nada | SQLite real pega SQL errado e constraint |
| contract | nada | valida o schema que o cliente consome |
| e2e | nada (clock fake) | prova o fluxo completo |

O que **não** se mocka: banco (na integração), schema OpenAPI e o relógio nos testes de
validade — o relógio é injetado, não `sleep`.

## Decisões técnicas

- **Marcadores** em vez de pastas mágicas: `pytest -m unit` roda em milissegundos.
- **Fixtures com factory** (`coupon`, `repository`, `client`, `clock`) evitam duplicação.
- **`--cov-fail-under=85`** no `addopts`: cobertura é gate, não relatório.
- **Contrato sem `schemathesis`**: validação explícita do OpenAPI + resposta real, sem
  dependência extra.
- **Clock fake**: expiração testada sem esperar o tempo passar.

- [`docs/TESTING.md`](docs/TESTING.md) — pirâmide, tabela risco → teste, como rodar.
- [`docs/INCIDENT_RESPONSE.md`](docs/INCIDENT_RESPONSE.md) — bug de cupom aplicado duas
  vezes e o teste que faltava.

## Segurança

- Payload validado por Pydantic (`gt`, `le`, `max_length`), `422` para entrada inválida.
- Erro de domínio não vaza stack; resposta `{"error", "detail"}`.
- SQL parametrizado; teste explícito de tentativa de injeção.
- Nenhum dado pessoal: só valores e códigos de cupom.
- CI roda `bandit`, `pip-audit`, `ruff`, `mypy` e a suíte completa.

- [`SECURITY.md`](SECURITY.md)
- [`docs/SECURITY_MODEL.md`](docs/SECURITY_MODEL.md)

## English summary

Testing-strategy reference for the fictional store `loja_01`: a pricing/coupon rule
exercised through a complete test pyramid — pure unit tests with parametrization,
use-case tests with fakes, SQLite integration, OpenAPI contract validation and E2E.
41 tests, 90.7% coverage with an 85% gate, pytest markers per layer, and an incident
postmortem of a double-applied coupon bug.
