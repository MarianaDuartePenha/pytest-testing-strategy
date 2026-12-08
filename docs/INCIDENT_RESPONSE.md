# Resposta a Incidentes — pytest-testing-strategy

Plano para **erro de cobrança por cupom aplicado duas vezes** no `loja_01`.
S1 = cobrança incorreta em produção com impacto financeiro; S2 = risco iminente;
S3 = divergência sem cobrança extra; S4 = bug detectado antes do deploy.

## 1. Detecção

Sinais:

- Total do pedido menor que o esperado em mais de um cupom (desconto duplicado).
- Reclamação de cliente ou divergência na conciliação diária.
- Teste novo de concorrência falhando no CI.

Consulta:

```sql
SELECT order_id, COUNT(*) AS aplicacoes, SUM(discount_cents) AS desconto
FROM order_discounts
WHERE created_at::date = CURRENT_DATE
GROUP BY order_id
HAVING COUNT(*) > 1;
```

## 2. Contenção (primeiros 15 minutos)

1. Desativar o cupom afetado (`UPDATE coupons SET active = false WHERE code = ?`).
2. Bloquear a rota de cotação que aplica cupom, se o impacto estiver crescendo.
3. Preservar logs e a tabela `order_discounts` antes de corrigir.
4. Comunicar o time financeiro para suspender o fechamento do dia.

## 3. Erradicação e recuperação

- Reprocessar os pedidos afetados e ajustar o valor cobrado/estornar a diferença.
- Corrigir a causa: a aplicação do cupom deve ser idempotente por
  `(order_id, coupon_code)` com constraint única no banco.
- Adicionar o teste que faltava: duas chamadas concorrentes para o mesmo pedido
  aplicam o desconto **uma vez**.
- Só reativar o cupom após o teste verde e a conciliação ajustada.

## 4. Evidências e forense

- Exportar `order_discounts`, logs de request e diffs de deploy.
- Hash SHA-256 dos arquivos; registrar quem coletou e quando.
- Não alterar registros antes de copiar.

## 5. Notificação (LGPD art. 48)

O bug é financeiro, não de exposição de dados. Se dados pessoais não foram expostos,
não há notificação à ANPD; clientes afetados são comunicados e reembolsados. Se houver
exposição, aplica-se o plano completo de vazamento.

## 6. Comunicação

> Assunto: Ajuste no valor do seu pedido — loja_01
>
> Prezado(a) cliente, identificamos que um cupom foi aplicado incorretamente no seu
> pedido. O valor correto é R$ [valor] e a diferença de R$ [diferença] foi [cobrada /
> estornada] em [data]. Nenhum dado pessoal foi exposto. Dúvidas:
> atendimento@loja01.example.

## 7. Pós-incidente

- RCA em 5 dias; ações com dono e prazo.
- Métricas: MTTD, MTTR, pedidos afetados, valor corrigido, recorrência.
- Ação estrutural: constraint única `(order_id, coupon_code)` e teste de concorrência
  no gate do CI.

## 8. Exemplo narrado (loja_01)

**T+0 — detecção.** A conciliação aponta 214 pedidos com dois registros de desconto do
mesmo cupom. O valor total descontado a mais é R$ 3.187,40.

**T+8min — contenção.** O cupom `BEMVINDA10` é desativado e a rota de cotação entra em
modo somente leitura. Os registros são exportados com hash antes de qualquer mudança.

**T+30min — causa.** O caso de uso lia o cupom, calculava e gravava o desconto em duas
etapas; duas requisições simultâneas do mesmo pedido passavam pela checagem antes de
qualquer gravação. Faltava unicidade no banco.

**T+2h — correção.** Cria-se `UNIQUE(order_id, coupon_code)` e o insert passa a ser
`ON CONFLICT DO NOTHING`, com o desconto calculado uma única vez. Dois testes novos:
um de integração (constraint) e um de concorrência com threads. Ambos falham no código
antigo.

**T+1 dia — ajuste financeiro.** Os 214 pedidos são recalculados; 198 tiveram estorno
automático e 16 foram cobrados da diferença com aviso prévio.

**T+5 dias — RCA.** Causa raiz: ausência de teste de concorrência e de constraint.
Ação: toda regra que grava dinheiro tem constraint de unicidade e teste concorrente.
