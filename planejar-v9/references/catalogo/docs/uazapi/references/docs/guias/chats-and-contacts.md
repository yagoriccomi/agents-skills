<!-- source: https://docs.uazapi.com/docs/collections/chats-and-contacts.md -->


# Chats e contatos

Um contato e um chat representam coisas diferentes. O contato descreve uma identidade/entrada da agenda; o chat é uma conversa. A existência de um chat não garante que o número esteja salvo na agenda.

## Consultar

- [Buscar chats](/endpoint/post/chat~find): filtros, ordenação e paginação dos chats locais.
- [Listar contatos](/endpoint/post/contacts~list): contatos conforme o escopo e filtros documentados.
- [Verificar número](/endpoint/get/contacts): verificação de números conforme a operação.
- [Consultar detalhes do chat](/endpoint/post/chat~details): detalhes do contato, conversa ou grupo selecionado.
- [Consultar foto do chat](/endpoint/post/chat~avatar): imagem da conversa sem carregar todos os detalhes.

Em `/chat/details`, `is_business` e `business_name` ajudam a identificar
contatos comerciais quando a instância conhece o nome da empresa.

`/chat/find` usa limite padrão 2000 quando não há limite positivo. Para uma interface, informe páginas menores explicitamente.

```json
{ "limit": 50, "offset": 0 }
```

## Paginação

Leia os metadados retornados, preserve os filtros entre páginas e encerre quando não houver mais resultados. Uma lista vazia é um resultado possível; não conclua que o token é inválido apenas porque a consulta não encontrou contatos.

## Atualização de interface

Carregue o estado inicial por HTTP e aplique eventos incrementais de [SSE ou webhook](/docs/integrations-webhooks). Preserve JIDs e IDs retornados; não remova sufixos para tentar unificar contato, grupo e newsletter.

Os dados disponíveis dependem da sessão e do histórico sincronizado. Não prometa que uma consulta local contém todas as mensagens já existentes no WhatsApp.

## Atendimento e CRM

Chats podem receber nome do lead, responsável, observações, campos
personalizados e etiquetas. Use `POST /chat/editLead` para atualizar os dados
comerciais e `POST /chat/labels` para organizar a conversa. Essas informações
servem para construir funis, filas de atendimento e Kanban sem alterar o contato
salvo no WhatsApp.
