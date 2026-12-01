<!-- source: https://docs.uazapi.com/reference/schemas/WebhookHealth.md -->

# WebhookHealth

```json
{
  "type": "object",
  "description": "Como o destino está respondendo. Os tempos (`avgMs`, `p95Ms`, `avgQueueWaitMs`, `timeouts`, `sample`), `since` e `lastSuccessAt` contam desde o último reinício do servidor ou desde que o webhook foi salvo; `failCount`, `failingSince`, `lastError` e `autoDisabledAt` ficam guardados no banco. Salvar o webhook de novo (`POST`) zera tudo isto.",
  "properties": {
    "status": {
      "type": "string",
      "enum": [
        "unknown",
        "ok",
        "slow",
        "very_slow",
        "failing",
        "disabled"
      ],
      "description": "Resumo, na ordem em que cada regra é conferida:\n- `disabled`: o servidor desativou o webhook depois de 24 horas sem nenhuma entrega boa e pelo menos 10 falhas (`autoDisabledAt`).\n- `failing`: há falhas seguidas (`failCount` maior que 0) e nenhuma entrega boa depois delas.\n- `unknown`: nenhuma tentativa desde o último reinício ou desde que o webhook foi salvo.\n- `very_slow`: a média de resposta passa de 5 segundos ou alguma tentativa ficou sem resposta em 30 segundos.\n- `slow`: a média de resposta é de 1 segundo ou mais.\n- `ok`: o resto.",
      "example": "ok"
    },
    "avgMs": {
      "type": "integer",
      "description": "Tempo médio de resposta do destino nas últimas 100 tentativas, em ms.",
      "example": 180
    },
    "p95Ms": {
      "type": "integer",
      "description": "95% das últimas 100 tentativas responderam em até este tempo, em ms.",
      "example": 420
    },
    "avgQueueWaitMs": {
      "type": "integer",
      "description": "Tempo médio que o evento esperou na fila do servidor antes de ser enviado, nas últimas 100 tentativas, em ms. Um valor alto com `avgMs` baixo indica fila acumulada, não receptor lento.",
      "example": 12
    },
    "timeouts": {
      "type": "integer",
      "description": "Tentativas sem resposta em 30 segundos, entre as últimas 100.",
      "example": 0
    },
    "sample": {
      "type": "integer",
      "description": "Quantas tentativas entram nos tempos (até 100). `0` ainda sem tentativas.",
      "example": 100
    },
    "since": {
      "type": "string",
      "format": "date-time",
      "description": "Desde quando os tempos são contados (UTC). Não vem se o servidor ainda não registrou nada deste webhook desde o último reinício; salvar o webhook já o registra.",
      "example": "2026-10-24T09:00:00Z"
    },
    "lastSuccessAt": {
      "type": "string",
      "format": "date-time",
      "description": "Última entrega com resposta 2xx, desde `since` (UTC). Não vem quando ainda não houve.",
      "example": "2026-10-24T14:31:07Z"
    },
    "failCount": {
      "type": "integer",
      "description": "Entregas que falharam de vez, seguidas, desde a última que deu certo. Conta todos os eventos, não só `messages`, e só depois da última nova tentativa (`retries`).",
      "example": 0
    },
    "failingSince": {
      "type": "string",
      "format": "date-time",
      "description": "Desde quando está falhando (UTC). Só vem enquanto `failCount` for maior que 0.",
      "example": "2026-10-24T10:02:41Z"
    },
    "lastError": {
      "type": "string",
      "description": "Último erro, com o evento na frente e até 200 caracteres.",
      "example": "messages: webhook returned non-success status: 502 Bad Gateway"
    },
    "autoDisabledAt": {
      "type": "string",
      "format": "date-time",
      "description": "Quando o servidor desativou o webhook (UTC). Para religar, corrija o receptor e salve de novo com `enabled: true`.",
      "example": "2026-10-25T10:12:03Z"
    }
  },
  "required": [
    "status",
    "avgMs",
    "p95Ms",
    "avgQueueWaitMs",
    "timeouts",
    "sample",
    "failCount"
  ]
}
```
