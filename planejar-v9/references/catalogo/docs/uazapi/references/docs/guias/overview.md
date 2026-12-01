<!-- source: https://docs.uazapi.com/docs/collections/overview.md -->


# Integre seu sistema ao WhatsApp

A uazapi oferece uma API HTTP para gerenciar sessões do WhatsApp, enviar mensagens e acompanhar eventos.

## O caminho de uma integração

Seu sistema usa a **Server URL** para chegar ao servidor da API. O **token da instância** identifica a sessão do WhatsApp. Um **webhook** entrega eventos de volta ao seu sistema.

1. Confirme sua [Server URL](/docs/server-url).
2. Entenda [instâncias e sessões](/docs/instances) e [credenciais](/docs/authentication).
3. Siga o [início rápido](/docs/getting-started).
4. Configure [webhooks](/docs/integrations-webhooks) e leia sobre [recuperação de falhas](/docs/errors-and-retries).

## Escolha como integrar

Use a [referência da API](/api) e os exemplos HTTP de cada operação. O contrato OpenAPI também pode ser usado para gerar um cliente na linguagem da sua aplicação.

As credenciais de administração do servidor devem permanecer no backend da sua aplicação.

## Documentação para agentes e IA

- [`llms.txt`](/llms.txt): índice resumido com links para guias e referências.
- [`llms-full.txt`](/llms-full.txt): contexto consolidado dos guias públicos.

Use o arquivo resumido para descoberta e o consolidado quando precisar fornecer contexto documental completo a um agente.
