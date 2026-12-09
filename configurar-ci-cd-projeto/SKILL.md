---
name: configurar-ci-cd-projeto
description: "Gera esteiras de CI/CD completas para análise estática, testes, build Docker e deploy automatizado para nuvem. ACIONAR sempre que o usuário disser: criar esteira, configurar CI/CD, github actions, gitlab ci, automatizar deploy, docker build, configurar pipeline."
---

# Configurar CI/CD do Projeto

Escreva a esteira que valida e publica o projeto, disparada pelo Git. A esteira precisa ser rápida: erro de lint aparece em segundos, não depois do build.

## Regras

1. **Gere o que foi pedido.** Pedido de CI não inclui deploy; pedido de deploy não inclui reescrever o Dockerfile. Diga em uma linha o que ficou de fora.
2. **Use os comandos do projeto.** Lint, tipos, testes e build vêm dos scripts existentes (`package.json`, `Makefile`, `pyproject.toml`) e do arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`). Não invente etapa para ferramenta que o projeto não usa.
3. **Barato antes do caro.** Lint e checagem de tipos rodam primeiro; testes depois; build Docker e deploy por último, e só se o anterior passou.
4. **Cache de dependências sempre.** Chave pelo lockfile; instalação reprodutível (`npm ci`, `pnpm install --frozen-lockfile`, `pip install -r` com cache).
5. **Nenhum segredo no YAML.** Token, credencial de nuvem e `DATABASE_URL` vêm dos Secrets do repositório (`${{ secrets.NOME }}` no GitHub, variáveis protegidas e mascaradas no GitLab).
6. **Código que falha não é publicado.** Deploy depende de todas as etapas de validação e só dispara na branch certa.
7. **Não dispare pipeline nem deploy para testar.** Valide o YAML e rode localmente os comandos que ele chama. Push é do usuário.

## Descoberta

Leia só o necessário: manifesto e lockfile (stack, gerenciador, scripts), `Dockerfile` e `docker-compose.yml` (há contêiner?), esteira já existente (edite em vez de recriar) e o remoto do Git (plataforma).

| Plataforma | Arquivo |
|---|---|
| GitHub Actions | `.github/workflows/<nome>.yml` |
| GitLab CI | `.gitlab-ci.yml` |
| Bitbucket Pipelines | `bitbucket-pipelines.yml` (regras adicionais na skill `jira-projeto`) |

Pergunte, em um lote único, só o que o repositório não responde: provedor de deploy, e quais branches publicam em quais ambientes. Faça as perguntas pela skill `perguntas-simples`.

## Desenho da esteira

| Ordem | Etapa | Quando roda |
|---|---|---|
| 1 | Lint e formatação; checagem de tipos | todo push e todo PR |
| 2 | Testes | todo PR e push na branch principal |
| 3 | Auditoria de dependências e análise estática de segurança | PR e branch principal, em paralelo aos testes; ou agendada, se for lenta |
| 4 | Build da aplicação | depois de 1 e 2 |
| 5 | Build e push da imagem Docker | só nas branches de deploy |
| 6 | Deploy e checagem de saúde | só nas branches de deploy |

Para manter rápido:

- Cancele execuções antigas da mesma branch (`concurrency` com `cancel-in-progress` no GitHub; `interruptible` no GitLab).
- Um mesmo commit não roda duas vezes por `push` e `pull_request`: restrinja `push` à branch principal.
- Etapas independentes rodam em paralelo; as caras declaram dependência das baratas (`needs`).
- Use filtro de caminho para pular a esteira em mudança só de documentação e, em monorepo, para rodar só o pacote afetado.
- Build Docker com cache de camadas (ex.: `cache-from`/`cache-to` do Buildx) e nunca em PR, salvo pedido.
- Defina `timeout` por etapa. E2E fica fora do caminho de todo push: etapa separada, só na branch principal ou manual.
- Fixe a versão das actions e imagens e a do runtime (a mesma de produção). Dê ao job a permissão mínima (`permissions`).

Exemplos de análise de segurança, conforme a plataforma: CodeQL, SAST do GitLab, `npm audit --audit-level=high`, `pip-audit`. Uma ferramenta por finalidade basta.

## Deploy

- **Por branch:** `main` publica em produção; `develop` ou `staging` em homologação. Mesma imagem e mesma configuração entre ambientes, mudando só as variáveis.
- **Alvos comuns:** frontend estático em Vercel, Netlify ou Render Static; backend em contêiner via registry para Render, AWS ou equivalente.
- **Depois de publicar:** chame a rota de saúde (`/health`); se falhar, a etapa falha.
- **Rollback:** registre no YAML ou no README o caminho (reimplantar a tag anterior). Use liberação gradual (canary, blue-green) só quando o provedor oferece e o usuário quer.
- **Produção** pede aprovação manual (environment protegido) até o usuário optar por automático.

## Dockerfile (quando faz parte do pedido)

Multi-stage: estágio `builder` com a toolchain instala e compila; estágio final leva só runtime e artefato, sem dependências de desenvolvimento. Copie manifesto e lockfile antes do código, para aproveitar o cache de camadas. Usuário não root, configuração por variável de ambiente e `.dockerignore` cobrindo `node_modules`, `.git` e `.env`.

## Fluxo

1. Descobrir stack, plataforma e o que já existe.
2. Perguntar o que faltou, em um lote.
3. Escrever o YAML (e o Dockerfile, se pedido).
4. Validar: sintaxe do YAML (ex.: `actionlint`, se instalado) e os comandos de lint e tipos localmente. Não rode a suíte completa nem o build Docker só para validar a esteira.
5. Entregar: arquivos criados, a ordem das etapas em uma linha e a seção "Secrets a cadastrar" com nome exato e finalidade de cada um (ex.: `RENDER_API_KEY`: token de deploy do Render) e onde cadastrar (GitHub: Settings > Secrets and variables > Actions; GitLab: Settings > CI/CD > Variables). Nunca peça nem escreva os valores.

## Não faça

- Colocar segredo no YAML ou no Git.
- Instalar dependências sem cache.
- Rodar build Docker ou E2E a cada push.
- Fazer push, disparar pipeline ou deploy por conta própria.
