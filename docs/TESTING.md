# Estratégia de Testes — pytest-testing-strategy

## Pirâmide

```
        ╱╲          e2e (6)         HTTP completo, clock fake
       ╱  ╲         contract (3)    OpenAPI × resposta real
      ╱────╲        integration (4) SQLite real + SQL injection
     ╱      ╲       unit (28)       domínio puro + caso de uso com fakes
    ╱────────╲
```

Base larga e rápida; topo pequeno e caro. Um bug de regra deve ser pego na base; o topo
prova que as peças se conectam.

## O que cada camada garante

| Camada | Garante | Não garante |
|---|---|---|
| unit | regra de desconto/frete, erros, arredondamento | SQL, serialização |
| integration | schema, SQL parametrizado, round-trip | contrato HTTP |
| contract | campos e tipos que o cliente recebe | comportamento de negócio |
| e2e | wiring HTTP + status codes | performance/carga |

## Tabela risco → teste

| Risco | Teste que cobre |
|---|---|
| desconto acima do subtotal | `test_discount_never_exceeds_subtotal` |
| cupom expirado aceito | `test_expired_coupon_raises`, `test_expired_coupon_is_400` |
| cupom inativo aceito | `test_inactive_coupon_raises` |
| mínimo ignorado | `test_minimum_not_met_raises` |
| frete grátis no limite errado | `test_shipping_threshold` (parametrizado) |
| SQL injection no código do cupom | `test_sql_injection_attempt_is_treated_as_literal` |
| contrato quebrado (campo removido) | `test_openapi_declares_quote_response_contract` |
| resposta com campo faltando | `test_quote_response_matches_contract` |
| validação de entrada furada | `test_invalid_payload_is_422` |

## O que mockar e o que não mockar

- **Mocke** o relógio (para validade) e o repositório nos testes de caso de uso.
- **Não mocke** o banco na integração — é lá que o SQL errado aparece.
- **Não mocke** o schema OpenAPI — o contrato é justamente o que se quer verificar.
- **Não use `sleep`**: o relógio é uma porta injetada (`Clock`).

## Como rodar

```bash
pytest                  # tudo, com cobertura e gate
pytest -m unit
pytest -m integration
pytest -m contract
pytest -m e2e
pytest --cov=src/testing_strategy --cov-report=html
```

## Fixtures (`tests/conftest.py`)

| Fixture | Papel |
|---|---|
| `clock` | relógio fake congelado em 2026-06-01, com `advance` |
| `coupon` | cupom `BEMVINDA10` (10%, mínimo 5.000) |
| `repository` | repositório em memória com o cupom |
| `client` | `TestClient` com app ligada ao repositório e ao clock |

## Regra de ouro

Todo bug corrigido entra com **um teste que falha no código antigo**. Sem isso, a
correção é incompleta.
