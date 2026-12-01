# Arquitetura

Todo sistema da v9 roda na Cloudflare: o template já é um Worker com D1, R2 e Better Auth. A arquitetura não escolhe a base de novo. Ela decide **o que o produto precisa além do template** e registra isso na spec, para nenhum implementador escolher um serviço sozinho no meio de um ticket.

## Pré-requisito: o plugin oficial da Cloudflare

As skills de cada serviço vêm do plugin oficial da Cloudflare (`cloudflare@cloudflare`, do repositório `cloudflare/skills`); elas não são copiadas para esta skill. No setup, confira se ele está instalado (por exemplo, `claude plugin list`, ou se as skills `cloudflare:*` aparecem na lista da sessão). Se faltar, pare e diga ao usuário como instalar:

```
claude plugin marketplace add cloudflare/skills
claude plugin install cloudflare@cloudflare
```

Depois de instalar, a sessão precisa ser reiniciada para as skills aparecerem.

Conferência de versão, também no setup: liste as pastas de `skills/` da versão mais nova instalada do plugin e compare com a tabela de "Qual skill do plugin". Skill nova que não está na tabela é lida pela `description` e usada se servir; skill da tabela que sumiu não é citada. Registre a versão conferida em `docs/decisoes.md` do produto (a tabela foi feita com a 1.0.4).

A [cloudflare-forum](catalogo/local/cloudflare-forum/SKILL.md), que lê o fórum da comunidade quando a documentação oficial não responde, vem copiada aqui. A `cloudflare-atlas`, que escolhe os serviços, não vem copiada: o setup a obtém do GitHub e a deixa em `~/.claude/skills/cloudflare-atlas/SKILL.md`. Ao despachar subagente, use esse caminho absoluto; ticket e spec citam só o nome da skill.

**Atlas no setup.** Se `~/.claude/skills/cloudflare-atlas/SKILL.md` não existe: `git clone --depth 1 https://github.com/thaleslaray/cloudflare-atlas ~/.claude/skills/cloudflare-atlas`. Se existe e é um clone git limpo desse repositório (`git -C ~/.claude/skills/cloudflare-atlas status --porcelain` vazio e `remote get-url origin` aponta para ele): `git -C ~/.claude/skills/cloudflare-atlas pull --ff-only`. Se tem mudança local ou não é git, não mexa, use como está e avise o dono. Sem rede: se a pasta já existe, siga com o que tem; se não existe, pare e mostre o comando do clone. Registre em `docs/decisoes.md` do produto o commit usado (`git -C ~/.claude/skills/cloudflare-atlas rev-parse --short HEAD`), junto do commit do setup.

## Sem Cloudflare

Se o usuário não quiser Cloudflare, diga logo no começo que a v9 não serve para isso: o template, o banco, o login e a publicação dependem dela. Não adapte o template para outra hospedagem.

## No grilling: perguntas de produto

Pergunte o que revela necessidade além do template, sempre em termos do produto, nunca do serviço. Só o que o pedido não responde:

- Quem usa: só a pessoa que pediu ou uma equipe? (a pergunta seguinte depende desta)
- Alguma coisa precisa aparecer na hora para outra pessoa (conversa, aviso, quadro compartilhado)?
- O sistema manda ou recebe e-mail além do código de login?
- Há tarefa que roda sozinha (lembrete, relatório, limpeza) ou trabalho demorado depois de um clique?
- Usa IA (resumo, resposta sugerida, busca por significado)?
- Conversa com outro sistema (WhatsApp, pagamento, planilha)? Recebe avisos dele?
- Guarda arquivos (foto, PDF, áudio)? De que tamanho?
- Pode pagar US$ 5 por mês na Cloudflare (plano pago)? Sem usuário disponível, a resposta recomendada é o gratuito, com o e-mail do login pelo Resend. Se o dono não tem provedor (nem Resend nem Email Service), a publicação real fica bloqueada até haver um; a prova no ar usa Worker de teste, com a sessão criada no banco dele ([publicação](publicacao.md)). Registre isso em `docs/decisoes.md` do produto.

Uma referência visual não é integração: "com a cara do WhatsApp" diz como o sistema parece, não que ele conversa com o WhatsApp. Quando a referência é de outro produto, pergunte se o sistema só se parece com ele ou se conversa com ele de verdade; a resposta muda a arquitetura inteira. Sem usuário disponível, a resposta recomendada é "só se parece", a menos que o pedido diga que integra; a integração vai para "Fora da Cloudflare" como futura.

Nunca pergunte "D1 ou Durable Objects?", "KV ou cache?" ou qual serviço usar: isso é decisão técnica, tomada com a atlas.

## Na spec: a seção "Arquitetura"

Quem escreve é a sessão de planejamento, lendo a `cloudflare-atlas` (o fluxo "architect a product" dela) antes de escolher. A `cloudflare-forum` só entra quando a atlas e a documentação oficial não esclarecem um erro, limite ou comportamento. Antes de citar limite, custo ou comportamento de um serviço, leia a página dele na atlas (`references/products/<slug>.md`), inclusive dos serviços do template e dos descartados: número de memória não entra na seção. O que a página não confirmar, marque como "a conferir" com o endereço da documentação oficial.

A seção tem:

1. **O que o template já resolve.** Os serviços que ficam (Worker, D1, R2, Better Auth, o que se aplicar) e as necessidades do produto que eles atendem sem serviço novo, com o como (por exemplo: "lembrete de retorno: uma coluna de data no D1, filtrada na tela, sem tarefa agendada"). Também os exemplos do template que o produto não usa, como o Durable Object `Counter` e as rotas de demonstração: diga o que sai e o que fica. Antes de decidir, leia no `AGENTS.md` do template o que cada peça faz: algumas parecem exemplo e não são. Ficam sempre: o cron (o cron do template roda o lembrete e o encerramento de conta), o R2 (guarda a foto de perfil, mesmo que o produto não tenha outros arquivos) e as proteções, como o limite de requisições do login. A tabela de exemplo `clientes` serve de molde para a primeira tela do produto: é renomeada ou trocada por uma migração nova, nunca editando a antiga; o ticket 01 mantém as migrações do template e não zera o histórico. O ticket 01 remove o que sai. As páginas públicas do template (landing, blog, docs e as de demonstração visual) não são decisão de arquitetura: o ticket 01 decide quais ficam, pela direção visual da spec. Remover um Durable Object exige uma migração nova (nunca editar a antiga: regra desta skill): o ticket 01 lê a `cloudflare:durable-objects` para fazer isso do jeito certo.
2. **Uma linha por necessidade extra:** necessidade do produto, serviço escolhido, alternativa descartada e motivo, e a skill do plugin que o implementador lê.
3. **Limites e custos que importam** para o produto: o plano assumido (gratuito ou pago) e por quê, o que é grátis, o que cobra, e os limites do plano que podem apertar (por exemplo, o tempo de CPU por requisição no gratuito). O e-mail do login vai aqui: fora do localhost o login recusa enviar o código sem provedor. No plano pago, usa o Email Service da Cloudflare; no gratuito, o Resend, registrado em "Fora da Cloudflare" (decisão do dono em 14/11/2026). A atlas manda não usar Resend e o trata como vazamento de stack: no plano gratuito essa regra dela não vale, porque o Email Service não envia lá. Preço citado da atlas leva a data da página e a marca "conferir antes de publicar".
4. **Fora da Cloudflare,** se algo não tiver resposta nela: diga qual peça externa e por quê, sem misturar em silêncio. Uma integração adiada para depois entra aqui também, marcada como futura, com a peça externa que ela vai exigir.

Produto sem necessidade extra tem a seção curta: o item 1, dizendo que o template basta, e o item 3. Ainda assim, registre os serviços descartados, com o motivo, sempre que o pedido convidar a pôr um (uma "cara de chat" convida a pôr tempo real): sem o registro, um implementador pode adicioná-lo sozinho.

### Qual skill do plugin

A tabela lista as 22 skills do plugin na versão 1.0.4, as que servem ao template primeiro:

| Skill | O que faz | Quando a v9 usa |
|---|---|---|
| `cloudflare:workers-best-practices` | Boas práticas de Workers em produção | Todo ticket que mexe no código do Worker |
| `cloudflare:wrangler` | Comandos e configuração do Wrangler | Mudar `wrangler.jsonc`, binding, migração, deploy (o template tem `wrangler.jsonc`) |
| `cloudflare:cf-cli` | A CLI `cf` e a escolha entre `cf` e Wrangler | Comandos da API da Cloudflare no terminal; projeto sem `wrangler.jsonc` |
| `cloudflare:workers-development` | Rodar e depurar Workers em desenvolvimento local, com Local Explorer | Depurar requisição local, ler e popular dados dos bindings |
| `cloudflare:cloudflare-app-bootstrap` | Levar o app a uma requisição local funcionando, com bindings, segredos e dados iniciais | Ticket 01, ao ligar o template pela primeira vez |
| `cloudflare:durable-objects` | Estado persistente e coordenação com Durable Objects | Tempo real, estado por sala, fila por usuário; remover o `Counter` do template |
| `cloudflare:cloudflare-email-service` | Envio e recebimento de e-mail (Email Sending e Routing) | Mandar ou receber e-mail no plano pago |
| `cloudflare:agents-sdk` | Aplicações com o SDK de Agents | Agente de IA, chat com modelo |
| `cloudflare:turnstile-spin` | Verificação anti-robô Turnstile, com Siteverify no servidor | Proteção contra robô em formulário |
| `cloudflare:web-perf` | Auditoria de carregamento, Core Web Vitals e Lighthouse | Lentidão, carregamento |
| `cloudflare:workers-profiling` | Perfil de CPU e memória de Workers e Durable Objects publicados | Estouro de tempo de CPU em produção |
| `cloudflare:frameworks-on-cloudflare` | Frameworks web (Astro, SvelteKit, Hono, SPA) em Workers | Só se o produto trocar a base do template por outro framework; em regra não se aplica |
| `cloudflare:cloudflare` | Escolhe produtos Cloudflare e encaminha para a skill certa; ajuda com páginas de erro 52x e 1xxx | Necessidade que não está na tabela; erro da Cloudflare em site publicado |
| `cloudflare:basin` | Análise de eventos em tabelas Iceberg no R2 | Não se aplica ao template: não há pipeline de análise |
| `cloudflare:k2` | Logs duráveis (K2 Streams) | Não se aplica ao template: não há fluxo de eventos |
| `cloudflare:nextjs-on-cloudflare` | Next.js em Workers com vinext | Não se aplica ao template: ele não usa Next.js |
| `cloudflare:sandbox-stable` | Apps de Sandbox no pacote estável | Não se aplica ao template: não há sandbox de código |
| `cloudflare:sandbox-next` | Apps de Sandbox na prévia `@next` | Não se aplica ao template: não há sandbox de código |
| `cloudflare:sandbox-migrate-to-next` | Migrar Sandbox do estável para `@next` | Não se aplica ao template: não há sandbox de código |
| `cloudflare:gateway-workers` | Workers chamados pela ação Forward do Gateway | Não se aplica ao template: é Cloudflare One |
| `cloudflare:cloudflare-one` | Zero Trust e SASE (Cloudflare One) | Não se aplica ao template: é rede corporativa |
| `cloudflare:cloudflare-one-migrations` | Migrar de VPN, SWG ou SASE para o Cloudflare One | Não se aplica ao template: é Cloudflare One |

Necessidades comuns que **não têm skill própria** no plugin: D1 (banco), R2 (arquivos), cron (tarefa agendada), KV e filas. Para elas, use a `cloudflare:cloudflare`, que encaminha, e a `cloudflare-atlas` para limites e API exatos. A `cf-cli` e a `wrangler` cobrem os comandos desses serviços.

Regra: só vale nome de skill que está nesta tabela; nunca invente um.

A tabela é ajuda, não a palavra final: o plugin muda de versão. Antes de escrever a seção, confira as skills `cloudflare:*` que aparecem na lista de skills da sessão; essa lista é a que vale, não a pasta do plugin no disco, que pode ter skills que a sessão não carrega. Se uma da tabela não existir mais, use a `cloudflare:cloudflare` para achar a substituta e registre a troca na seção.

## Precedência

A seção de arquitetura da spec vence a atlas e as skills do plugin. Elas informam a escolha; depois de registrada, ninguém a troca num ticket porque uma delas recomenda outra coisa. Se um implementador achar que a decisão está errada, ele para e aponta, em vez de mudar.

## Nos tickets

O `to-tickets` leva a linha da arquitetura para o ticket que usa o serviço: o critério de aceite cita o serviço e a skill. O implementador não tem a ferramenta `Skill`: o orquestrador resolve o caminho absoluto do `SKILL.md` da skill na versão mais nova instalada do plugin (a do cache com a maior versão, conferida por `claude plugin list`; há várias cópias em `~/.claude/plugins`) e o escreve no pedido de despacho do subagente, nunca no ticket: o ticket e a spec citam só o nome da skill (`cloudflare:wrangler`). O implementador lê esse arquivo antes de escrever a primeira linha do serviço, e a `cloudflare-atlas` quando precisar de limite, parâmetro ou API exatos. Todo ticket que mexe no Worker lê a `cloudflare:workers-best-practices`.

## No fim

Conferido no [fechamento](fechamento.md), passo 1, e em nenhum outro momento.
