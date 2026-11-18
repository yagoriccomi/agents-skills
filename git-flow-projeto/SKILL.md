---
name: git-flow-projeto
description: "Gerencia ciclo de vida do Git local e Bitbucket. Configura repositório, chaves SSH, hooks, .gitignore seguro e resolve conflitos de forma assistida. Dispara integração com Jira. ACIONAR sempre que o usuário disser: inicializar git, configurar repositório, resolver conflito, comitar, fazer push, criar branch, git flow."
---

# Git Flow do Projeto

Conduza o Git do projeto, do repositório novo ao push, com histórico legível e sem segredo versionado. Faça a operação pedida; o setup completo é só para repositório novo ou quando o usuário pedir.

## Regras

1. **As regras do projeto vencem esta skill.** Convenção de branch, de commit e de provedor vem do arquivo de regras (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`) e do histórico existente. Sem convenção, use a desta skill.
2. **Commit atômico em Conventional Commits.** Uma mudança lógica por commit: `feat:`, `fix:`, `chore:`, `refactor:`, `docs:`, `test:`.
3. **Branch curta e nomeada.** `feature/<tarefa>` ou `bugfix/<erro>`, criada da base correta e integrada cedo.
4. **Nenhum segredo no Git.** Antes de cada commit, confira o que está em stage. `.env`, chave privada ou token em stage: pare e avise. Segredo já versionado: avise, oriente tirar do rastreamento e trocar a credencial.
5. **Push, merge e force exigem pedido ou confirmação.** Commit local pedido não autoriza push. Merge na branch principal é do usuário. `push --force` nunca em branch compartilhada; em branch pessoal, só com confirmação e com `--force-with-lease`. O mesmo vale para `reset --hard`, apagar branch e reescrever histórico.
6. **Conflito de regra de negócio não se resolve no automático.** Veja a seção Conflitos.

## Handshake com o Jira

Mediado pelo arquivo de regras do projeto, para a pergunta ser feita uma única vez.

- Procure o registro (ex.: seção `## Integrações`, linha `Jira: ...`). Se existe aceite ou recusa, respeite e não pergunte de novo.
- Sem registro, pergunte uma vez, junto com as outras decisões pendentes: **"Iniciar o gerenciamento das tarefas?"**
- Recusa: grave `Jira: recusado pelo usuário em <data>`.
- Aceite: grave `Jira: aceito em <data>` e siga a skill `jira-projeto` (leia `../jira-projeto/SKILL.md`). Daí em diante, branches, commits e PRs levam a chave da issue.

A `jira-projeto` faz o inverso: sem repositório Git, ela oferece esta skill e grava a resposta no mesmo arquivo.

## Repositório novo

Só quando não há `.git/` ou o usuário pediu configuração.

1. **Ambiente.** `git --version`. Para Bitbucket por SSH: `ssh -T git@bitbucket.org`. Sem chave, passe o guia abaixo; os comandos de chave são do usuário.

   ```text
   1) Gerar:    ssh-keygen -t ed25519 -C "seu-email@exemplo.com"
   2) Copiar a chave pública:    cat ~/.ssh/id_ed25519.pub
   3) Bitbucket: Avatar > Personal settings > SSH keys > Add key. Testar: ssh -T git@bitbucket.org
   ```

   Só a chave pública vai para o Bitbucket. A privada não sai da máquina nem aparece na conversa.
2. **Estado.** `git status`: o que está sem rastreio, se há segredo prestes a entrar, se o histórico já é público.
3. **`.gitignore`.** Cubra no mínimo: segredos (`.env`, `*.pem`, `*.key`), dependências e build (`node_modules/`, `dist/`, `.next/`, `__pycache__/`, `target/`), sistema e IDE (`.DS_Store`, `.idea/`, `.vscode/`). Em repositório existente, acrescente só o que falta.
4. **Iniciar.** `git init`, branch principal e remoto por SSH quando informado.
5. **Hooks, se o projeto tem linter ou testes.** Proponha Husky com lint-staged: `pre-commit` roda lint e formatação só nos arquivos em stage; `commit-msg` valida Conventional Commits. Testes no hook, apenas os relacionados aos arquivos alterados; a suíte completa fica para o CI. Instale só com o aceite do usuário.
6. **Registrar** no arquivo de regras a convenção de branch e commit adotada e o resultado do handshake.

## Operação do dia a dia

- **Branch:** atualize a base e crie `feature/` ou `bugfix/`; com Jira ativo, inclua a chave (`feature/PROJ-123-login`).
- **Commit:** revise `git diff --staged`, adicione arquivos pelo nome (evite `git add -A` às cegas) e escreva a mensagem no padrão.
- **Chave do Jira:** com a integração ativa, ponha a chave na mensagem: `feat(login): valida sessão PROJ-123`. Comandos de Smart Commit (`#comment`, `#time`, transição de status) escrevem no Jira: use só quando o usuário pedir e nunca invente tempo gasto.
- **Pull:** prefira `git pull --rebase` em branch pessoal; não faça rebase de branch compartilhada.
- **Antes do merge:** condense commits de correção rápida (squash) quando a branch for só sua.
- **Pull request:** descreva o porquê da mudança e como testar. Abra o PR; não aprove nem mergeie.

## Conflitos

1. Liste os arquivos em conflito e classifique: mecânico (import, formatação, lockfile, linhas vizinhas independentes) ou de regra de negócio.
2. Mecânico: resolva e informe o que fez. Lockfile: regenere pelo gerenciador, não edite à mão.
3. Regra de negócio ou intenção ambígua: mostre a intenção de cada lado, proponha o código fundido e espere o "ok" antes de gravar.
4. Depois de resolver, rode só os testes dos arquivos tocados e conclua o merge ou rebase. Em dúvida no meio, `git merge --abort` ou `git rebase --abort` preserva o estado anterior.

## Não faça

- Fazer push, merge ou force sem pedido ou confirmação.
- Commitar segredo, ou exibir chave privada ou token.
- Mesclar regra de negócio conflitante sem aprovação.
- Perguntar sobre o Jira quando o arquivo de regras já registra a resposta.
- Rodar a suíte inteira de testes a cada commit, ou pular hooks com `--no-verify`.
