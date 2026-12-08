# Arquitetura — pytest-testing-strategy

```
interfaces/api.py        FastAPI: POST /quotes, GET /health
application/
  quote_order.py         caso de uso (busca cupom, chama domínio)
  ports.py               CouponRepository, Clock
domain/
  pricing.py             Coupon, Quote, quote_order, desconto, frete
  errors.py              erros tipados
infrastructure/
  adapters.py            InMemory, SQLite, SystemClock
main.py                  composition root (cupons de demonstração)
```

Dependências: `interfaces → application → domain`; `infrastructure` implementa as portas
de `application`; `domain` não importa FastAPI, SQLite nem `datetime.now`.

## Fluxo de `POST /quotes`

```
QuoteRequest (Pydantic: subtotal>0, coupon<=40)
  → QuoteOrder.execute
      → repositório.find_by_code(code normalizado)
      → clock.now()
      → quote_order(subtotal, coupon, now)
          → coupon.validate (ativo, validade, mínimo)
          → desconto = piso(subtotal * percent / 100)
          → frete = 0 se (subtotal - desconto) >= 20000, senão 1990
          → Quote
  → QuoteResponse
```

## Por que essa separação facilita testar

- `quote_order` é pura: entrada + `now` → saída. Teste sem mock.
- O caso de uso depende de duas portas pequenas: fakes triviais.
- A API é uma casca fina: o E2E não precisa de banco real.

## Decisões

1. **Centavos inteiros** em vez de `float`.
2. **Erros tipados** por motivo (expirado, inativo, mínimo), o que permite testes
   específicos e mensagens melhores.
3. **Normalização do código** no value object, não no banco.
4. **Contrato validado no OpenAPI**, sem dependência de `schemathesis`.
5. **Marcadores** por camada para rodar feedback rápido no desenvolvimento.
