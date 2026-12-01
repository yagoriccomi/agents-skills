---
name: docs-uazapi
description: Documentação completa da uazapi (uazapiGO, API HTTP não oficial de WhatsApp) — instâncias e sessões, conexão por QR code ou código de pareamento, Server URL, autenticação com os headers `token` e `admintoken`, envio de texto, mídia, áudio, contato, localização, menus, botões, carrossel, enquete, PIX e status, envio assíncrono e filas, mensagem em massa (sender), webhooks e SSE (eventos messages, messages_update, connection, history, chats, contacts, groups, labels, presence, call), download de mídia, chats, contatos, bloqueios, etiquetas, grupos e comunidades, canais/newsletters, catálogo Business, respostas rápidas, CRM de leads, proxy, integração Chatwoot, erros, retries e changelog. Use SEMPRE que aparecer "uazapi", "uazapiGO", "uazapi.com", "admintoken", "/send/text", "/instance/init", "token da instância", ou quando a tarefa for integrar, depurar ou revisar código que fala com um servidor uazapi (payload de webhook, JID/LID, campo de mensagem, status de entrega, rota, erro HTTP). Consulte esta skill ANTES de responder de memória: a API mudou de forma na 3.0.0 e o que o modelo lembra costuma estar velho.
---

# uazapi — documentação oficial local

Espelho integral de `https://docs.uazapi.com`: todas as páginas em markdown, mais o contrato OpenAPI, em `references/`. A data, a versão da API e a contagem estão em `references/coletado-em.txt`. Cada arquivo começa com `<!-- source: URL -->`; cite essa URL ao responder.

É o texto oficial, sem edição. Se a documentação viva divergir, vale a viva (§5).

## 0. Primeiro passo, toda vez: atualizar o acervo

Ao carregar esta skill, antes de ler qualquer referência, rode:

```bash
python3 <pasta desta skill>/scripts/atualizar-docs.py
```

Leva poucos segundos e imprime `ok: N páginas, M operações, API X, data`. Uma vez por conversa basta; não repita a cada consulta.

- Mudou a versão da API em relação ao que estava em `references/coletado-em.txt`? Avise o usuário e leia a página nova em `references/docs/changelog/`.
- Falhou (sem rede, site fora do ar)? O acervo anterior é mantido. Siga com ele e diga ao usuário que a atualização falhou e de quando é a coleta em uso.

## 1. Como achar a página certa

Busque em vez de folhear.

```bash
R=<pasta desta skill>/references
grep -i "send/media" $R/rotas.txt          # rota -> operationId -> arquivo
cat $R/docs/reference/operacoes/sendMedia.md
grep -ril "excludeMessages" $R/docs        # por campo ou assunto
```

`references/rotas.txt` tem uma linha por operação: `MÉTODO /rota | operationId | tag | resumo`. O `operationId` é o nome do arquivo em `docs/reference/operacoes/`. Para listar tudo de uma área, filtre pela tag: `grep "| Grupos e Comunidades |" $R/rotas.txt`.

## 2. Mapa

| Caminho em `references/` | O que tem |
|---|---|
| `docs/guias/` | 21 guias de fluxo: `getting-started`, `server-url`, `instances`, `authentication`, `concepts` (JID, LID, identificadores), `integrations-webhooks`, `messages-and-media`, `media-downloads`, `message-queues`, `bulk-messaging`, `message-delivery`, `message-history-retention`, `errors-and-retries`, `groups`, `newsletters`, `business-catalog`, `chats-and-contacts`, `proxy`, `web-embed`, `integrations`, `overview` |
| `docs/reference/operacoes/` | **Um arquivo por operação** (162): método, rota, credencial, parâmetros, corpo, respostas e exemplos. Fonte exata para campo, enum e default |
| `docs/reference/webhooks/` | Um arquivo por evento (14): finalidade, campos e exemplo de payload |
| `docs/reference/schemas/` | Objetos compartilhados (26): `Message`, `Chat`, `Instance`, `Webhook`, `WebhookEvent`, `Group`, `ApiError`… |
| `docs/reference/tags/` | Só o título de cada grupo; a lista de rotas por grupo está em `rotas.txt` |
| `docs/changelog/` | Uma página por versão, da 2.1.0 à atual. Use para "isso mudou?" e para migração |
| `openapi-bundled.json` | Contrato OpenAPI completo. Use com `jq` e para gerar tipos ou cliente |
| `llms-full.txt` | Todos os guias num arquivo só, para dar contexto de uma vez |
| `llms.txt`, `release.json`, `sitemap.xml` | Índice oficial, versão com hash de cada documento, lista de URLs |

Consulta direta ao contrato:

```bash
jq '.paths["/send/text"].post.requestBody' $R/openapi-bundled.json
jq '.components.schemas.Message' $R/openapi-bundled.json
```

## 3. Fatos de orientação (conferidos no acervo)

- **Server URL:** cada ambiente tem o seu endereço base, fornecido pelo administrador do servidor. O contrato traz `https://{subdomain}.uazapi.com` (`free` ou `api`) só como exemplo; não presuma que o servidor de demonstração hospeda a instância. Token de um servidor não vale em outro. Leia `docs/guias/server-url.md`.
- **Duas credenciais, em header próprio, sem `Authorization: Bearer`:** `token` (uma instância: conexão, mensagens, chats, grupos, webhook da instância) e `admintoken` (servidor inteiro: criar e listar instâncias, webhook global, rotação). A credencial de cada rota está na página da operação.
- **SSE:** `/sse?token=...&events=...` leva o token na query, porque o `EventSource` não manda header.
- **Webhook:** `POST /webhook` com `url`, `events` e `excludeMessages`. `All` ou lista vazia assina tudo, menos `status_posts` e `newsletter_messages`. `addUrlEvents` e `addUrlTypesMessages` acrescentam segmentos ao caminho da URL de destino. Para evitar laço de resposta, veja a diferença entre `wasSentByApi` e `fromMeYes` em `docs/guias/integrations-webhooks.md`.
- **Rotação de token:** `POST /instance/token/rotate` e `POST /admin/token/rotate`.

## 4. Regras de uso

1. Antes de citar rota, campo, enum, limite ou formato de payload, abra o arquivo da operação, do evento ou do schema. Não responda de memória.
2. Payload de webhook: leia o evento em `docs/reference/webhooks/` e o schema correspondente (`Message`, `Chat`, `WebhookEvent`). Não deduza o formato a partir de outra API de WhatsApp.
3. Identificadores (número, JID, LID, id de mensagem): `docs/guias/concepts.md` antes de normalizar ou comparar.
4. Código que o usuário vai rodar: HTTP direto, com Server URL e tokens vindos de configuração. `admintoken` fica no backend; nunca em `VITE_*`, `NEXT_PUBLIC_*`, log ou repositório.
5. Falha de entrega, repetição e reconciliação: `docs/guias/errors-and-retries.md` e `docs/guias/message-delivery.md`.
6. Ao responder, diga a versão da API e a data de coleta quando o detalhe puder ter mudado.
7. A uazapi usa o WhatsApp de forma não oficial. Para a API oficial da Meta, a skill é `docs-meta`.

## 5. Atualizar o acervo e conferir a página viva

A atualização do §0 funciona assim: o site entrega cada página em markdown puro, então o script baixa os `.md` listados no `sitemap.xml` e no `llms.txt`, o contrato e o `release.json`, e regenera `rotas.txt`. Se alguma página falhar, o acervo anterior é mantido.

Para conferir uma página só, sem recoletar tudo, troque o caminho local pela URL do cabeçalho `source`:

```bash
curl -sL https://docs.uazapi.com/reference/sendText.md
```

Mudou a versão? Compare `release.json` (`apiVersion`, `contractSha256`) e leia a página nova em `docs/changelog/`.
