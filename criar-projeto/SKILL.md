---
name: criar-projeto
description: "Projeta a arquitetura, define a stack e gera a base de um software novo: estrutura de pastas, arquivo de regras do projeto, README, docker-compose dos serviços acessórios e scripts.bat/.sh de start/stop/restart. Usa ambiente nativo quando a stack exige SDK do host (ex.: React Native). ACIONAR sempre que o usuário disser: criar projeto, começar projeto, iniciar projeto, estruturar um app ou sistema, montar a estrutura de pastas, definir a arquitetura, definir a stack, bootstrap, scaffold, novo repositório, gerar o CLAUDE.md, README inicial, docker-compose do projeto, criar app mobile."
---

# Criar Projeto

Entregue a base de um projeto novo: stack decidida, pastas criadas, regras registradas e um ambiente local que sobe com um comando.

## Regras

1. **Gere o que o escopo pede.** Monólito modular primeiro; microsserviço, cache, fila ou camada extra só entram com necessidade atual declarada.
2. **Domínio isolado.** As regras de negócio não dependem de framework, biblioteca nem banco. Rota, controlador, serviço e repositório ficam em camadas separadas.
3. **Ambiente local faz parte da entrega.** Todo scaffold sai com `docker-compose.yml` (ao menos para os serviços acessórios) e `scripts/dev.bat` e `scripts/dev.sh` com `start`, `stop` e `restart`.
4. **Docker quando cabe, nativo quando não cabe.** Aplicação que exige SDK do host (Android Studio, JDK, Xcode, emulador) roda nativa; só os serviços acessórios vão para contêiner.
5. **Nenhum segredo versionado.** Credencial e porta vêm do `.env`; o repositório leva só o `.env.example`, sem valores reais.
6. **Pergunte só o que muda a arquitetura**, em um lote único: plataformas, integrações obrigatórias, restrição de hospedagem, pela skill `perguntas-simples`. O resto você decide e justifica.
7. **Ferramenta entra por necessidade.** Cada item da stack responde a um requisito do escopo e a algo que o time sabe manter. Não adicione biblioteca, serviço ou ferramenta de IA por estar na moda.

## Stack

Padrão, salvo se o escopo pedir outra coisa: Node.js com Fastify ou Express, React com Vite, React Native, TypeScript, Supabase/PostgreSQL e Docker.

Divirja quando o problema pedir: SQL para integridade transacional rígida, NoSQL para esquema flexível e leitura de alto volume. Justifique a escolha em 2 a 4 linhas, com o custo real de cada opção descartada.

## Fluxo

1. **Entender.** Feche objetivo de negócio, plataformas e o que está fora do escopo. Leia o que o usuário já escreveu antes de perguntar.
2. **Decidir a stack** conforme a seção acima.
3. **Estrutura de pastas.** Apresente a árvore em Arquitetura em Camadas ou Clean Architecture, com uma linha por camada. Leia [`references/estruturas.md`](references/estruturas.md) quando precisar de um modelo de árvore para backend, frontend React ou monorepo, e adapte ao tamanho do projeto.
4. **Arquivo de regras do projeto.** Gere `CLAUDE.md` a partir de [`assets/CLAUDE.template.md`](assets/CLAUDE.template.md), preenchido com as decisões reais: objetivo, stack, padrões, estrutura, comandos do ambiente local e a regra de manter o README atualizado. Crie também, na raiz, `AGENTS.md` e `GEMINI.md`, cada um com uma única linha:

   ```markdown
   Leia e siga as regras em [CLAUDE.md](./CLAUDE.md).
   ```

   Assim qualquer agente carrega as mesmas regras, com uma só fonte.
5. **README.** Gere `README.md` a partir de [`assets/README.template.md`](assets/README.template.md): o que o sistema é, que problema resolve, como instalar, o comando único que sobe o ambiente e as variáveis de ambiente conhecidas.
6. **Infraestrutura local**, conforme a seção abaixo.
7. **Complementos, quando a stack pedir:** `.gitignore` (dependências, build, `.env`), `.env.example` e, se o usuário quiser CI, indique a skill `configurar-ci-cd-projeto`.
8. **Fechar.** Mostre a árvore final e o comando que sobe o ambiente (sem acesso a arquivos, entregue cada artefato em bloco de código separado). Não instale dependências nem suba contêineres sem pedido; isso é da skill `rodar-projeto`.


## Infraestrutura local

Os scripts partem de `assets/scripts/dev.bat.template` e `assets/scripts/dev.sh.template`; o compose parte de `assets/docker-compose.template.yml`.

**Web, API e banco (Docker).** O `docker-compose.yml` cobre a aplicação e os serviços acessórios (banco, cache, fila). Use healthcheck em cada serviço, a mesma versão major de produção e só as portas necessárias expostas. Os scripts chamam `docker compose up -d`, `down` e `restart`. Remova do template o serviço que a arquitetura não usa.

**Mobile ou stack com SDK do host (nativo).**

- O `docker-compose.yml` cobre apenas os serviços acessórios, como o banco que a API consome.
- O README ganha a seção de pré-requisitos do host: links do JDK e do Android Studio (ou Xcode) e as variáveis de ambiente do sistema (`ANDROID_HOME`, `JAVA_HOME`, `PATH`).
- Os scripts rodam os comandos nativos (ex.: `npm install && npx react-native run-android`) e sobem junto os serviços do compose, quando houver.

## Depois do scaffold

O arquivo de regras gerado já registra esta obrigação para o projeto: atualizar o README no mesmo ciclo de trabalho quando surgir variável de ambiente nova, mudança no comando de instalar ou rodar, serviço novo no compose, integração de terceiros essencial ou módulo principal concluído. Mudança em serviço local também atualiza o `docker-compose.yml` e os scripts.

## Não faça

- Entregar scaffold sem compose e sem os scripts de ambiente.
- Containerizar aplicação que exige SDK do host.
- Colocar segredo no código, no compose ou no Git.
- Criar microsserviço ou abstração "para o futuro".
- Duplicar as regras em `AGENTS.md` ou `GEMINI.md`; eles só apontam para o `CLAUDE.md`.
