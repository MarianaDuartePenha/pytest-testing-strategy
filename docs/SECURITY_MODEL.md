# Modelo de Segurança — pytest-testing-strategy

## Classificação

| Campo | Classificação | Controle |
|---|---|---|
| `coupon_code` | Interno | normalizado; não é segredo |
| `percent_off`, `min_subtotal_cents` | Interno | validados no domínio |
| `expires_at`, `active` | Interno | comparados com clock do servidor |
| `subtotal_cents` | Interno | faixa 1..100.000.000 |

Não há dado pessoal neste serviço.

## Fronteira de confiança

```
Cliente ──► HTTP (Pydantic) ──► caso de uso ──► domínio ──► repositório
           valida faixa         orquestra      valida cupom   parametrizado
```

O cliente **não** envia desconto nem total: envia subtotal e código; o servidor
recalcula. Isso impede manipulação de preço.

## Controles

| Controle | Arquivo |
|---|---|
| Limites de payload | `interfaces/api.py` |
| Validação de cupom | `domain/pricing.py` |
| Normalização de código | `domain/pricing.py` |
| SQL parametrizado | `infrastructure/adapters.py` |
| Erro genérico | `interfaces/api.py` |
| Teste de injeção | `tests/integration/test_sqlite_repository.py` |

## Riscos residuais

- Abuso de cupom por reutilização: precisa de registro de resgate por cliente.
- Sem rate limit: um gateway/WAF deve limitar chamadas.
- Sem autenticação: a identidade do cliente não é conhecida.
