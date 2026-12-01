# Publicação

Os tickets P1 (publicar), P2 (reteste e carga), P3 (desempenho no ar) e P4 (limpeza da conta de teste) do [fechamento](fechamento.md), do tipo `publicação`: feitos pela sessão principal e só com o "sim" do usuário; até lá, P1 fica com `Blocked by: sim do usuário`. A mecânica é da skill `deploy` do template (`.claude/skills/deploy/SKILL.md`): login na Cloudflare, banco criado com local antes do primeiro deploy e bucket criado nele, `BETTER_AUTH_URL` obrigatória, segredos de produção em `.prod.vars`, migração remota, deploy, réplica de leitura, região do Worker e medição de desempenho com o k6. Este documento diz o que a v9 acrescenta antes e depois dela. Veio do protocolo de publicação da v8 (`publicacao-cloudflare.md`), recortado ao template.

O que a skill `deploy` e o `AGENTS.md` dizem que precisa do "sim" do usuário continua precisando: o `wrangler deploy`, qualquer comando `--remote`, os segredos e o teste de carga. A autorização do fluxo não cobre esses passos. O "sim" é recebido pela sessão principal, que roda ela mesma os comandos que mexem na conta (deploy, `--remote`, segredos, apagar recursos). Se a própria skill roda dentro de um subagente, ele para antes de P1 e devolve a publicação a quem o criou. Recebido o "sim", a sessão principal tira `sim do usuário` do `Blocked by` de P1. Subagente nunca publica, mesmo com um "sim" repassado por outro agente.

## Decidido cedo

No grilling, junto da arquitetura, fica registrado em `docs/decisoes.md`:

- **A conta da Cloudflare** e **o nome do sistema** (vira o nome do Worker e do banco).
- **O domínio.** Sem domínio próprio, o sistema sai em `<nome>.<conta>.workers.dev` e isso não trava a primeira entrega; o domínio entra depois.
- **O plano** (gratuito ou pago) e o e-mail do login que ele implica: Resend no gratuito, Email Service da Cloudflare no pago ([arquitetura](arquitetura.md)).
- **Staging,** se o produto vai ter versões frequentes: um segundo ambiente publicado, com banco próprio, para testar antes do real. Sem pedido, não há staging.

O que a sessão principal roda e confere (deploy, migração, segredos, a rajada de login, a limpeza) vai na hora para uma seção dela no relatório da publicação, com os comandos e as saídas resumidas: o conferente da entrega só aceita o que tem arquivo (numa prova, quatro afirmações da entrega existiam só na conversa e voltaram como "sem prova"). Ao pegar o ticket P1, a sessão principal mostra de uma vez a sequência inteira (deploy, migrações `--remote`, segredos, reteste, carga, medição das telas e, se for teste, a limpeza: P2, P3 e P4), com o destino e o que será criado na conta. O "sim" vale para essa sequência mostrada; não se pergunta de novo a cada comando ou ciclo. Comando fora dela pede outro "sim".

## Antes de pedir o sim

O que um comando de leitura responde não se pergunta ao dono. Antes de mostrar a sequência e pedir o "sim", a sessão principal confere, só com leitura:

- **A conta:** `wrangler whoami` diz quem está logado e quais contas existem; com mais de uma, qual tem o domínio.
- **O domínio:** se está na Cloudflare (`dig NS <domínio>` ou a lista de zonas da conta).
- **O envio de e-mail:** se já está habilitado para o domínio (no plano pago, `wrangler email sending list`; no gratuito, se o segredo do Resend existe e o domínio de envio está verificado).
- **Os nomes:** Worker, banco e bucket com o nome do sistema ainda livres na conta.

O pedido de "sim" vai com isso conferido e traz só o que depende do dono: o endereço, o remetente, os e-mails liberados. Na prova de 19/11/2026 o coordenador perguntou se o envio de e-mail estava habilitado e avisou de um passo no painel; um comando mostrava que já estava. O dono cobrou: "você não checou?".

## Antes de publicar

- **Nada aberto que bloqueie:** falha crítica ou alta, pendência de segurança ou de dados. Não se publica um sistema desprotegido só para ter um endereço.
- **Dados de exemplo fora** (ticket F7).
- **Nada de facilidade de desenvolvimento no ar:** o código de login no log, os atalhos de localhost e as rotas de demonstração só funcionam em desenvolvimento, como o template já faz; confira.
- **Segredos novos,** nunca os de desenvolvimento, e nunca no chat nem no git. Segredo copiado de outro sistema do dono (a lista de e-mails liberados, o remetente) vem só com o valor que serve: o `EMAIL_FROM` de outro produto traz o nome dele (numa prova, o código de login do Zapfunil chegou assinado "ZapCRM"); grave o endereço com o nome deste produto.
- **Provedor de e-mail configurado é bloqueio.** Sem ele, o template recusa o login com 503 `EMAIL_NAO_CONFIGURADO` (antes, na prova de 15/11/2026, respondia "código enviado" e o erro só aparecia no log): ninguém entra. O bloqueio continua: não publique sem o provedor do plano (Resend ou Email Service). Se o dono não tem nenhum dos dois, a publicação real fica bloqueada até haver um; a prova no ar usa o Worker de teste do parágrafo sobre sessão no banco, abaixo. Registre isso em `docs/decisoes.md` do produto.
- **Conta fixada.** Se o login da Cloudflare tem mais de uma conta, o Wrangler pergunta qual usar e trava a automação: fixe a conta escolhida (a que tem o domínio) com `CLOUDFLARE_ACCOUNT_ID` em cada comando.

## Publicar

Siga a skill `deploy` do template, passo a passo, na sequência já mostrada e confirmada (acima); qualquer comando que mexe na conta e não estava nela pede outro "sim". Publique de uma worktree descartável da `main` e rode `npm ci` nela: a pasta principal pode estar sem uma dependência que um ticket acrescentou numa worktree, e o build quebra por isso. Sem domínio próprio, o endereço `workers.dev` só é conhecido no fim do primeiro deploy: publique sem a `BETTER_AUTH_URL` e grave-a logo em seguida com `wrangler secret put BETTER_AUTH_URL`, antes de qualquer teste. Se o endereço já é conhecido (nome de teste escolhido, abaixo), ponha `BETTER_AUTH_URL` no próprio `.prod.vars` e dispense o `secret put`.

**Banco criado à mão, migração antes do deploy.** Quando o banco é criado antes do primeiro deploy (para fixar o local, como abaixo), aplique as migrações `--remote` antes de publicar: senão o sistema fica no ar sem tabela até a migração rodar. Se a skill `deploy` do projeto ainda mandar migrar depois (versão antiga do template, que supunha o banco criado pelo deploy), vale esta ordem.

**Domínio informado, publica-se nele.** Se o dono deu um domínio próprio e ele já está na Cloudflare, a publicação é direta nele, com `workers.dev` e as URLs de preview desligados, e a `BETTER_AUTH_URL` já no `.prod.vars`. O nome de teste em `workers.dev` é para quando não há domínio.

**Uma prova que falha para a sequência.** Não encadeie as provas e o deploy com `;`: use `&&` ou confira o código de saída de cada comando antes do próximo. Atenção ao `(comando; echo "saida=$?")`: o grupo sai com 0 mesmo quando o comando falha, e o `&&` seguinte roda. Rode as provas na cópia ANTES de trocar os nomes de teste: os testes de configuração do produto (nome do Worker, roteiro de carga) falham de propósito com a cópia já editada, e numa prova essa falha esperada passou junto com o deploy sem ninguém olhar. Numa prova, o deploy saiu com os testes de unidade falhando, e só se soube depois.

**Nome de teste** (protótipo funcional, ou um Worker de teste do produto): na worktree descartável, antes do build, troque `name` e `database_name` no `wrangler.jsonc` e o `appConfig.url` para `https://<nome>.<subdominio>.workers.dev`, sem commit. O template tem banco, então o `wrangler.jsonc` vem com a região do Worker fixa perto dele (`placement.region`), e o banco e o Worker nascem juntos no mesmo lugar: ANTES do deploy, crie o D1 com o `--location` que casa com a região do `wrangler.jsonc` (`npx wrangler d1 create <database_name novo> --location enam` para `aws:us-east-1`) e grave o `database_id` na worktree (sem commit). Sem isso, a criação automática do primeiro deploy põe o banco perto de quem rodou o comando e não aceita local. Na mesma cópia, troque também os `namespace_id` dos limites de pedidos quando a conta já tem outro Worker do mesmo produto (uma versão anterior com os mesmos números dividiria o limite com ele). O subdomínio `workers.dev` da conta sai de uma leitura (`GET /accounts/<id>/workers/subdomain` da API, com o token do `wrangler login`): com ele, a `BETTER_AUTH_URL` vai no `.prod.vars` antes do deploy. Não use `wrangler deploy -c outra-config` (o deploy lê a config que o plugin do Vite gera no build, e a outra falha com "assets ... missing directory") nem `--name` (não troca o nome do D1, que seria o mesmo do deploy real). Toda mudança no `wrangler.jsonc` pede `npm run build` de novo antes do deploy: o deploy lê a configuração que o build gerou (`dist/server/wrangler.json`), não a do projeto. Se a criação automática do bucket falhar (na prova de 20/11/2026, a listagem de buckets da API respondia "internal error" 10001 e o deploy parava), crie o bucket pelo nome (`wrangler r2 bucket create <nome>-bucket`), grave `bucket_name` no `wrangler.jsonc` da cópia e refaça o build.

**Deploy lento não é deploy travado.** Rode o `wrangler deploy` com um limite de tempo (`perl -e 'alarm shift; exec @ARGV' 400 npx wrangler deploy` no macOS, que não tem `timeout`) e, antes de repetir, confira se ele já não publicou (`npx wrangler deployments list`). Numa prova, o upload do Worker ficou parado minutos depois dos arquivos, o deploy foi repetido e saíram duas versões do mesmo código; o relatório tem de dizer qual vale.

Depois do deploy:

- **Confira que o endereço serve a versão nova** (o commit da entrega), e não uma antiga em cache. Comando com saída de sucesso não prova o comportamento.
- **E-mail do login:** confirme que o código chega de verdade numa caixa, não só que foi aceito para envio. Sem isso, ninguém entra no sistema publicado.

## Reteste no ar

Os passos 1 a 3 são o ticket P2; o passo 4 é o P3 (só depois do fim do k6); o passo 5 é o P4 (só depois do P3).

No ar, o código de login vai por e-mail, e o agente não lê a caixa de ninguém. Por isso:

1. **O usuário entra uma vez** com uma conta de teste (um e-mail dele, só para teste), no navegador do app. O agente usa essa sessão. Nunca crie um atalho de login para teste em produção.
2. **O agente roda as jornadas críticas** no endereço publicado: entrar, criar, recarregar e ver salvo, editar, apagar, sair; as permissões que a spec define. Dados de teste marcados com "[QA]". O despacho diz quantos códigos de login ele pode pedir (o número que o dono autorizou) e que passar disso é parar e perguntar: na prova de 17/11/2026 o agente pediu 5 contra 3 autorizados.
3. **Velocidade (P2, carga):** o passo 7 da skill `deploy` mede o desempenho com o k6, com metas prontas (página estática abaixo de 100 ms, pública abaixo de 300 ms, logada abaixo de 500 ms, gravação abaixo de 600 ms, erro abaixo de 1%). Compare também com os tempos da seção "Jornadas" da spec. O roteiro de carga do template usa a tela de clientes de exemplo: ajuste-o às telas do produto antes de rodar, e só rode com o "sim" do usuário, porque ele consome cota da conta. Rotas com limite de leitura por IP (como a página pública com limitador próprio) saem do roteiro: a carga sai toda de um IP e mediria só o 429. Rode a carga antes de testar "sair", que apaga a sessão usada por ela. O template limita pedidos por usuário (60 por minuto): uma sessão só mede o 429. Crie várias contas de carga, cada uma com a sua sessão no `SESSOES_JSON` do roteiro: a escada chega a 50 pedidos por segundo, e com 20 contas o limite estourou e deu 500 em 1% dos pedidos (17/11/2026); com 40, nenhuma falha (18/11/2026), liberadas na lista de e-mails quando o cadastro é restrito, e apague-as junto com o Worker de teste. O roteiro (`load/rotas.json`) pode vir com a gravação desligada (`escrita: null`, nas duas últimas provas): ligue-a criando e apagando um registro do produto, com campos que passam na validação dele (telefone `"11987654{n}"`, por exemplo; o do roteiro foi reprovado), ou a meta de gravação fica sem medir. Se a descoberta automática dos ids das funções do servidor falhar no build, leia `CRIAR_FN_ID` e `APAGAR_FN_ID` (o mapa id → nome da função) em `dist/server/assets/__tanstack-start-server-fn-resolver-*.js`. O reteste e o k6 podem rodar juntos, porque usam contas diferentes.
4. **Telas no ar (P3):** depois do k6, sem carga, a medição do [desempenho](desempenho.md): registros do servidor (consultas em fila por rota, onde o Worker rodou) e o script de navegador (pedidos e tempo de troca de cada tela). Entra na mesma sequência mostrada antes do "sim". Antes da limpeza, confira o `cf-placement`. Com a região fixa do template e o banco em ENAM, o esperado é `remote-IAD`; confira também com `wrangler d1 info` onde o banco ficou. Outra coisa (por exemplo `local-GIG`, como na prova de 17/11/2026, quando a colocação automática ficou 56 minutos no Rio sem mover) é achado do template (distância entre Worker e banco): registre-o. Produto sem banco: a região fixa já foi tirada no ticket 01, e `local-XXX` é o esperado.
5. **Limpeza (P4):** no fim, encerre a conta de teste pela tela. O encerramento tira as sessões e os dados dela na hora, mas a linha do usuário só some quando a tarefa agendada do template a expurga, depois do prazo (7 dias): confira que não sobrou sessão nem registro de teste, e registre que o usuário de teste sai no expurgo. Num Worker só de teste, apagar o banco resolve.

**Antes de o dono testar,** e também depois de cada ação relevante dele no sistema publicado (conectar uma conta, parear um número, importar dados):

- **Diga o que a tela de login mostra.** Com cadastro só para e-mails liberados, a tela responde igual para quem tem e para quem não tem acesso. Avise o dono disso antes do primeiro teste, com o texto exato que ele vai ver.
- **Compare o entregue com o gravado.** Havendo integração, consulte o serviço de fora e o banco publicado e compare as contagens (o que o serviço entregou, o que o sistema gravou). Relate em duas colunas: provado no serviço real, provado só no servidor falso ([integrações](integracoes.md)). Na prova de 19/11/2026 o serviço entregou 45 conversas e o sistema mostrou 3; quem viu foi o dono.

Sem provedor de e-mail no teste (num Worker de teste, nunca no real), a sessão do reteste pode ser criada direto no banco remoto daquele Worker, com o cookie assinado pelo segredo dele, e apagada junto. O script [sessao-teste.mjs](../scripts/sessao-teste.mjs) faz isso: lê o `BETTER_AUTH_SECRET` do `.prod.vars` e gera o SQL (uma linha em `user` e outra em `session`, do Better Auth) e os cookies `__Secure-better-auth.session_token=<token>.<base64(hmac-sha256(segredo, token))>`, codificados para URL. Aplique o SQL com `wrangler d1 execute DB --remote --file <saida.sql>` (um `--remote` a mais, dentro da sequência do "sim"). Os cookies ficam num arquivo de modo 600 fora do projeto e são apagados na limpeza (P4). Foi assim nas provas de 15/11/2026 (Prosa) e 16/11/2026 (agenda de barbearia: jornadas J1 a J6 no ar, k6 em escada com p95 de 20 ms no estático, 45 ms no público e 485 ms no logado, sem erro).

Com staging, o reteste completo e a carga rodam lá, onde o código de login pode sair no log; no real fica só a conferência curta das jornadas críticas.

## Depois

Para olhar os erros do servidor publicado, use `wrangler tail` em segundo plano, encerrando o processo depois (no macOS não existe o comando `timeout`).

**Quando o dono diz que é bug,** monte a reprodução antes de opinar sobre a causa: a mesma chamada fora do sistema, a página da documentação, o registro do servidor. Nas provas, uma causa era de fora (a reprodução mostrou em minutos) e outra era do sistema, depois de o coordenador ter afirmado o contrário sem ler a documentação.

**Diagnóstico com credencial de produção** (ler um token guardado no banco publicado, decifrar com a chave do `.prod.vars`, chamar o serviço de fora com a credencial real): só com pedido explícito do dono para diagnosticar aquele problema. A saída é sempre redigida, nenhum segredo vai para o chat, para arquivo nem para o registro, e o dono é avisado depois do que foi lido e do que foi chamado. Fora disso, não se toca em credencial de produção.

Os itens do passo 6 da skill `deploy` (retorno do login social, domínio de envio do Resend, domínio próprio desligando `workers.dev` e as URLs de preview, réplica de leitura do banco) entram no relatório de entrega: feitos, ou pendentes com o próximo passo. Não se diz "publicado" sem o reteste no ar.
