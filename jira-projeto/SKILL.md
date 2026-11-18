---
name: jira-projeto
description: "Orquestra ALM via Atlassian (Jira e Bitbucket Pipelines). Cria Epics, Histórias, Bugs e configura CI/CD para bloqueio de merges defeituosos. ACIONAR sempre que o usuário disser: gerenciar jira, criar tarefas, gerar épico, criar ci/cd bitbucket, integrar atlassian, pipeline bitbucket."
---

# Jira do Projeto

Gerencie o trabalho no Jira com rastreabilidade entre issue, branch, commit e PR. Gestão de tarefas e pipeline do Bitbucket são partes separadas: execute só a que foi pedida.

## Regras

1. **As regras do projeto vencem esta skill.** O arquivo de regras (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`) diz o site, a chave do projeto (`PROJ-`) e se o Jira pode ser escrito.
2. **Ler é livre; escrever exige pedido ou confirmação.** Criar, editar, transicionar, comentar, mencionar, lançar horas e vincular são escritas. Pedido explícito ("crie as histórias do épico X") já autoriza aquilo que nomeia. Lote proposto por você (ex.: épicos derivados da arquitetura) é apresentado antes e criado depois do "ok".
3. **Leia antes de editar.** Aplique só a mudança pedida e preserve a descrição formatada e os campos fora do escopo.
4. **Releia depois de escrever** e informe chave e link de cada item.
5. **Não duplique após timeout.** Escrita que falhou ou expirou: consulte o estado antes de repetir.
6. **Não invente** responsável, prazo, prioridade, estimativa, horas nem transição. Tipos de issue, campos obrigatórios e transições vêm dos metadados reais do projeto.
7. **Pedido de Jira não autoriza código**, pipeline nem alteração no repositório.

## Handshake com o Git

Mediado pelo arquivo de regras do projeto. Só se aplica quando o pedido envolve repositório (pipeline, vínculo de commits); consulta ou edição de issue não depende de Git.

- Há `.git/` com remoto, ou registro no arquivo de regras (ex.: seção `## Integrações`, linha `Git: ...`): siga sem perguntar.
- Sem repositório e sem registro, pergunte uma vez: **"Deseja inicializar e configurar o repositório Git agora?"**
- Aceite: siga a skill `git-flow-projeto` (leia `../git-flow-projeto/SKILL.md`) e volte a este fluxo.
- Recusa: grave `Git: configuração recusada pelo usuário em <data>` e prossiga com o que não depende de repositório.

A `git-flow-projeto` faz o inverso: ela oferece o Jira e grava `Jira: aceito` ou `Jira: recusado` no mesmo arquivo. Se você chegou aqui por um aceite, não pergunte de novo.

## Tarefas no Jira

Use o conector do Jira disponível na sessão. Confirme site e projeto pelo arquivo de regras ou pelo contexto verificado; o provedor do Git não determina o Jira.

- **Conferir:** leia e apresente, sem modificar. Em busca, peça só os campos necessários e limite a quantidade de resultados.
- **Criar:** procure duplicata, verifique tipos e campos obrigatórios, crie no projeto correto e vincule ao épico ou item pai.
- **Editar:** conforme as regras 3 e 4.
- **Transicionar:** consulte as transições disponíveis antes. Não encerre item por supor que a implementação está pronta.

**Conteúdo da issue.** Título claro; descrição com contexto, escopo e critérios de aceite quando úteis. Épico se ancora em um valor de negócio concreto e se divide em histórias entregáveis; bug traz passos para reproduzir, resultado esperado e resultado obtido.

**Backlog inicial a partir da arquitetura** (quando pedido): leia os módulos e manifestos do projeto, proponha os épicos e as histórias em uma lista curta, espere o "ok" e crie em lote.

**Sem conector disponível:** prepare o conteúdo das issues em texto pronto para colar e diga que nada foi publicado. Não invente comando de CLI nem resultado.

## Rastreabilidade

- Depois de definir o projeto, registre no arquivo de regras o prefixo da chave (ex.: `PROJ-`).
- Branch, commit e PR levam a chave da issue: `feat: adiciona login PROJ-123`.
- Comandos de Smart Commit (`#comment`, `#time`, `#in-progress` e outras transições) escrevem no Jira: use só quando pedidos, com transição que existe no workflow.

## Bitbucket Pipelines (quando pedido)

Gere ou revise `bitbucket-pipelines.yml` na raiz. Para GitHub Actions ou GitLab CI, use a skill `configurar-ci-cd-projeto`.

- Cache de dependências, e etapas baratas antes das caras: lint e tipos, depois testes, depois build, depois deploy.
- A suíte de testes roda em `pull-requests`; pipeline vermelho bloqueia o merge. A proteção da branch principal ("exigir build verde") é configurada pelo usuário no painel do Bitbucket: entregue o passo a passo.
- Análise estática de segurança e auditoria de dependências, uma vez por pipeline.
- Serviço em contêiner: build multi-stage, imagem final só com runtime, usuário não root. Build de imagem só na branch de deploy.
- Deploy só na branch principal, depois dos gates, com checagem de saúde e caminho de rollback. Passo de deploy novo entra como manual até o usuário pedir automático.
- Segredos por Repository variables ou Deployment variables (`$NOME`), nunca literais no YAML.

Não dispare pipeline nem deploy para testar. Valide a sintaxe e os comandos localmente.

## Entrega

Em poucas linhas, separando: issues criadas ou alteradas (chave e link), arquivos preparados, o que foi de fato aplicado e o que ficou pendente. Quando houver pipeline, liste as variáveis a cadastrar (nome e finalidade, sem valor) e onde: Repository settings > Repository variables ou Deployments.

## Não faça

- Escrever no Jira sem pedido ou contra o arquivo de regras do projeto.
- Repetir uma criação sem conferir se a anterior entrou.
- Sobrescrever a descrição inteira para mudar um trecho.
- Repetir a pergunta do handshake quando a resposta já está registrada.
