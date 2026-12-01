<!-- source: https://docs.uazapi.com/docs/collections/integrations.md -->


# Integrações

A API pode alimentar CRMs, plataformas de atendimento, automações, painéis de
campanhas e interfaces próprias. Cada instância mantém uma sessão e uma
credencial separadas, permitindo atender vários clientes com isolamento.

## Fluxo recomendado

1. Seu sistema autentica o usuário e identifica a conta correta.
2. Recupera somente o token da instância autorizada.
3. A aplicação chama a API HTTP.
4. Webhooks alimentam automações e persistência durável.
5. SSE atualiza interfaces em tempo real enquanto estão abertas.

## Responsabilidades da integração

- guardar tokens fora do navegador e dos logs;
- validar a permissão do usuário antes de cada operação;
- prevenir loops de webhook;
- tratar eventos duplicados ou fora de ordem;
- aplicar retry apenas quando a operação permitir;
- respeitar limites e o header `Retry-After`;
- manter correlação entre requests, mensagens e eventos.

Comece pelo [início rápido](/docs/getting-started) e depois configure
[Webhooks e SSE](/docs/integrations-webhooks).
