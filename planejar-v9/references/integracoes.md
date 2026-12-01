# Integrações: a documentação vem antes da spec

Todo serviço de terceiros que o produto usa (WhatsApp, pagamento, e-mail fora do template, CRM, IA, qualquer API ou webhook) ganha uma **skill de documentação** dentro do projeto antes de a spec ser escrita. Ela é o texto oficial do serviço, raspado inteiro e guardado no repositório. Sem ela, a spec não começa.

O motivo é uma prova: em 19/11/2026 um CRM foi construído a partir de um resumo da API feito por um subagente. O resumo descrevia a versão 2.6.9; o servidor do dono rodava a 3.0.0. O servidor falso dos testes saiu do mesmo resumo, então 415 testes de unidade e 58 jornadas de navegador passaram confirmando um contrato que não existia. O produto foi publicado com uma rota inexistente. Uma leitura da documentação oficial achou dez divergências em quatro minutos. Resumo e memória do modelo servem para orientar; rota, campo, enum e limite saem da página oficial.

## Quando

No grilling, assim que o pedido ou uma resposta citar um serviço de fora. A pergunta "o que revela necessidade além do template" já levanta as integrações; cada uma que aparecer passa por este documento antes do passo 3. Vale nos dois modos: no protótipo navegável, que não tem código de integração, basta registrar o serviço e a versão; a skill de documentação é criada antes do protótipo funcional.

## O que perguntar ao dono

Uma rodada, junto das outras do grilling:

- **Qual serviço e qual versão.** A versão que o servidor ou a conta dele roda hoje, não a mais nova. Se ele não souber, uma chamada de leitura descobre (abaixo).
- **Onde se configura.** "Quem cadastra o endereço e a credencial: você, uma vez, no terminal, ou alguém, na tela do sistema?" É decisão de produto: numa prova, assumir o terminal custou uma rodada inteira de correção com o produto pronto.
- **Pode fazer uma chamada de leitura agora?** Com o "sim", dez minutos no serviço real antes da spec (abaixo).

Quando o dono pergunta "isso não deveria ser de tal jeito?", é pedido, não dúvida: faça, sem levantamento de alternativas.

## A skill de documentação

Fica em `.claude/skills/docs-<serviço>/` no projeto e entra no commit do planejamento. Assim todo implementador a lê pelo caminho e toda sessão futura a encontra.

- **Já existe pronta?** O catálogo da v9 traz as mais comuns em `catalogo/docs/` (hoje: WhatsApp oficial da Meta e uazapi). Copie a pasta para o projeto e rode o atualizador dela. Se a pessoa já tem uma skill `docs-<serviço>` instalada, copie essa, depois de atualizá-la.
- **Não existe?** Crie agora, raspando o site oficial da documentação:
  1. Procure primeiro o que o serviço publica para máquina: `llms.txt`, `llms-full.txt`, o contrato OpenAPI (`openapi.json`, `swagger.json`), o `sitemap.xml` da documentação e a página de changelog.
  2. Baixe **todas** as páginas da referência e dos guias, em markdown, uma por arquivo, com a URL de origem na primeira linha (`<!-- source: URL -->`). Use a ferramenta de leitura de páginas que a sessão tiver; sem nenhuma, `curl` e conversão para markdown. Texto integral, sem editar e sem resumir.
  3. Guarde o contrato (OpenAPI) inteiro, se houver, e gere `rotas.txt` com método e caminho de cada operação.
  4. Escreva `coletado-em.txt` com a data, a versão da API e a contagem de páginas e operações.
  5. Escreva o `SKILL.md` da pasta: o que é, como achar a página de uma operação (busca por rota e por palavra), a versão e a data da coleta, e a regra "se a documentação viva divergir, vale a viva".
  6. Se a raspagem foi por script, deixe o script na pasta (`scripts/atualizar-docs.*`), para refazer depois.

  O molde é a `catalogo/docs/uazapi/`: mesma estrutura de pastas.
- **Não deu para raspar** (documentação atrás de login, PDF, serviço sem documentação pública)? Pare e diga ao dono o que falta; peça o acesso, o arquivo ou o contrato. Não siga de memória.

Raspar é tarefa de um subagente no modelo de execução; conferir que veio inteiro é do orquestrador: a contagem de páginas bate com o sitemap ou o índice, e três operações que o produto vai usar são abertas e lidas.

## A versão

Compare a versão que o dono usa com a de `coletado-em.txt`. Diferente? A documentação é da versão dele ou a spec registra a diferença e o que muda (a página de changelog diz). Uma cópia do catálogo com mais de 30 dias é atualizada antes de ser usada.

## Uma chamada real, antes da spec

Com o "sim" do dono e a credencial dele: autenticar, listar um recurso, criar algo descartável e apagar, receber um evento se houver webhook. As respostas reais ficam em `.scratch/<feature>/integracao/<serviço>/`, sem credencial e sem dado pessoal, e alimentam o servidor falso dos testes. Sem o "sim", a spec registra que nenhuma chamada real foi feita.

A chamada de leitura usa **os mesmos parâmetros que o produto vai usar** (formato, filtros, campos pedidos), não a chamada padrão: numa prova, a amostra real da lista veio no formato completo, o produto usa o compacto, e só uma leitura depois da implementação mostrou que o nome da agenda vinha em 16 de 50 conversas e que o total da paginação ignorava o filtro de grupos. Quando a spec muda a forma da chamada, a leitura é refeita.

A mesma leitura mostra o que **já está configurado** na conta: webhooks de outro sistema, automações, outras instâncias. A conta do dono costuma ser compartilhada com o que ele já tem rodando. Leia na documentação o efeito de cada operação de escrita do produto sobre essa configuração ("cria ou atualiza o existente", "substitui a lista"), e a spec diz como o produto convive com ela: nenhuma operação do produto apaga ou sobrescreve o que não foi ele que criou. Numa prova, o modo simples do `POST /webhook` da uazapi ("gerencia um único webhook por instância") teria trocado o webhook de outro CRM do dono pelo do produto novo; o modo com `action: "add"` e o `id` guardado convive com ele.

Credencial com mais poder que o produto precisa (token de administrador no lugar do token da instância, chave da conta inteira no lugar de uma restrita) não vai para o produto: a chamada de leitura descobre a credencial certa, e a spec registra qual é.

Quando o pedido cita um produto de referência ("com a cara do WhatsApp"), olhe também o comportamento dos dados nele, não só a aparência: de onde vem cada lista, o que aparece vazio, o que carrega sob demanda. Numa prova, modelar "conversa nasce de mensagem" sem conferir fez o CRM mostrar 3 conversas das 45 que o serviço entregou. Cada suposição de modelagem é conferida na documentação ou vira pergunta.

## Na spec: a seção "Integrações"

Uma linha por serviço: nome, versão da API, data da coleta, o nome da skill de documentação, onde a credencial é configurada, e a lista das operações que o produto usa, cada uma com a URL oficial da página dela. Operação que não está na documentação não entra na spec. A spec diz também o que acontece no serviço de fora quando o dono desliga a integração e quando encerra a conta: o que o produto criou lá (webhook, assinatura, recurso) sai junto, e o "baixar meus dados" inclui o que o produto guarda sobre a integração, sem segredo. Numa prova, encerrar a conta apagava a pista do webhook em cascata e deixava o webhook vivo no servidor do dono, apontando para um endereço morto.

A spec do Matt não leva caminho de arquivo do projeto, então os caminhos locais (`.claude/skills/docs-<serviço>/...` de cada página) ficam em "Para o despacho", no `docs/decisoes.md`, de onde o despacho de cada ticket os copia.

## Nos tickets

- O despacho de todo ticket que toca a integração traz o caminho da skill de documentação e das páginas das operações daquele ticket. O implementador lê a página antes de escrever a chamada.
- O servidor falso dos testes é escrito do contrato (de preferência gerado do OpenAPI) e das respostas reais guardadas, nunca de um resumo. Ele recusa rota, campo e valor que o contrato não tem.
- Lacuna na spec sobre a integração (um estado que a documentação lista e a spec não trata, por exemplo) é relatada, não decidida pelo implementador.

## No fim

Dois tickets entram no catálogo do [fechamento](fechamento.md) quando a spec tem a seção "Integrações":

- **Auditoria da integração**, antes da correção única: um agente só de leitura compara o código com a documentação oficial, operação por operação (rota, método, campos, enums, erros, eventos), e lista as divergências por gravidade.
- **Fumaça no serviço real**, com o "sim" do dono, antes da revisão final e também no protótipo funcional: autenticar, listar, criar um recurso descartável, configurar o webhook, a ação principal do produto (por exemplo, enviar uma mensagem de texto). Suíte verde contra servidor falso não prova integração. Antes da publicação, o webhook alcança o servidor local por um túnel rápido (`cloudflared tunnel --url http://localhost:<porta>`): abra o app pelo endereço do túnel e deixe `BETTER_AUTH_URL` vazio, porque com ela fora do localhost o template deixa de imprimir o código de login no log (numa prova, o login deu 500). A configuração que já existia na conta (webhooks de outro sistema) é conferida antes e depois por contagem e hash, sem imprimir os valores. Capturas da fumaça mostram dado real do dono: guarde só as de estado, sem nome, número ou mensagem.

A entrega diz, em duas colunas, o que foi provado no serviço real e o que foi provado só no servidor falso. Depois de publicar, o orquestrador compara o que o serviço entregou com o que o app gravou antes de o dono testar ([publicação](publicacao.md)).
