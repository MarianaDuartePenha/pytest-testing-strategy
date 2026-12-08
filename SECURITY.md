# Política de Segurança — pytest-testing-strategy

## Versões suportadas

| Versão | Suporte |
|--------|---------|
| 1.0.x  | ✅       |

## Como reportar

- Canal: `security@loja01.example` (fictício).
- Confirmação em até **2 dias úteis**; correção crítica em **7 dias**.
- Disclosure coordenada em **90 dias**.
- Não abra issue pública com detalhe explorável.

## Modelo de ameaças (STRIDE)

| Ameaça | Cenário | Controle | Onde está |
|---|---|---|---|
| Spoofing | Cliente falsifica cupom | Cupom vive no servidor, não no cliente | `domain/pricing.py` |
| Tampering | Alterar `subtotal_cents` para pagar menos | Validação de faixa; total recalculado no servidor | `interfaces/api.py` |
| Repudiation | Negar que usou cupom | Sem estado de uso neste recorte (roadmap: ledger de resgate) | — |
| Information disclosure | Vazar código de cupom de campanha | Código não é segredo; sem PII na resposta | `interfaces/api.py` |
| DoS | Payload gigante/percentual extremo | `gt`, `le`, `max_length` e validação de percentual | `interfaces/api.py`, `domain/pricing.py` |
| Elevation | Aplicar cupom inativo/expirado | Validação no domínio antes do cálculo | `domain/pricing.py` |

## Controles implementados

- [x] Validação Pydantic com limites — `interfaces/api.py`
- [x] Regra de negócio no servidor, nunca no cliente — `domain/pricing.py`
- [x] Erros de domínio sem stack trace — `interfaces/api.py`
- [x] SQL parametrizado — `infrastructure/adapters.py`
- [x] Teste de tentativa de SQL injection — `tests/integration/`
- [x] Sem PII no modelo de dados — só cupom e valores
- [x] `bandit` e `pip-audit` no CI

## Dados tratados

| Dado | Classificação | Onde |
|---|---|---|
| Código do cupom, percentual, mínimo, validade | Interno | memória/SQLite |
| Valores em centavos | Interno | request/response |
| Dados pessoais | **Nenhum** | — |

## Limites conhecidos

- Não há controle de uso único por cliente (necessário para evitar abuso de cupom).
- Sem autenticação: a API é um recorte didático da regra de preço.
- SQLite em memória no app de demonstração; sem persistência entre restarts.

## Verificação local

```bash
pip install -e ".[dev]"
ruff check .
mypy src
bandit -r src -ll
pytest
```
