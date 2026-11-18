---
name: rodar-projeto
description: "Prepara o ambiente e executa o projeto localmente: dependências, .env, serviços acessórios e servidor em segundo plano. Registra os comandos no README e no arquivo de regras do projeto e devolve os links de acesso. ACIONAR sempre que o usuário disser: rodar projeto, subir ambiente, como eu rodo isso, executar localmente, ligar o servidor, start."
---

# Rodar Projeto

Coloque o projeto no ar na máquina do usuário e devolva o link. Suba uma vez, pelo caminho mais curto, sem refazer o que já está pronto.

## Regras

1. **Leia antes de rodar.** O arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`) e o README costumam trazer comando, porta e variáveis. Se trazem, use e pule a descoberta.
2. **Use o que já existe.** Script `dev.bat`, `dev.sh`, `start.*`, `Makefile` ou script do `package.json` vence qualquer comando montado à mão. Use o gerenciador que o lockfile indica.
3. **Não refaça o que está atualizado.** Instale dependências só se faltarem ou se o lockfile for mais novo que a instalação. Faça build só se o modo de execução exigir e o artefato estiver ausente ou desatualizado. Não recrie contêiner saudável.
4. **Suba uma vez.** Antes de iniciar, verifique se a porta já responde; se o projeto já está no ar, devolva o link e pare. Não reinicie sem motivo.
5. **Servidor em segundo plano.** Inicie o servidor sem bloquear a sessão, leia o log de boot para confirmar e siga. Não rode em primeiro plano esperando o processo terminar.
6. **Nenhum segredo exposto.** Configuração sensível vive no `.env`, fora do Git. Em log, instrução ou resposta, cite o nome da chave, nunca o valor.

## Descoberta

Só quando as regras do projeto e o README não respondem. Leia apenas o que existir:

| Arquivo | O que dá |
|---|---|
| `package.json` e lockfile | scripts `dev`/`start`, gerenciador (npm, yarn, pnpm), porta |
| `docker-compose.yml`, `Dockerfile` | serviços acessórios (banco, cache, fila) e portas |
| `requirements.txt`, `pyproject.toml`, `manage.py` | projeto Python, ambiente virtual, comando |
| `go.mod`, `pom.xml`, `Cargo.toml`, `Gemfile` | outras stacks e seus comandos |
| `.env.example`, `.env.sample` | variáveis que o projeto exige |
| `scripts/`, `Makefile` | comandos prontos |

## Fluxo

1. **Verificar o estado.** Projeto já no ar? Dependências instaladas? `.env` presente? Contêineres rodando (`docker compose ps`)?
2. **Preparar só o que falta**, nesta ordem:
   - Dependências (`npm ci`, `pnpm install`, `pip install -r requirements.txt` etc.).
   - `.env`: se falta e existe `.env.example`, copie e liste os nomes das chaves que o usuário precisa preencher. Não invente valor de segredo. Confirme que `.env` está no `.gitignore`.
   - Serviços acessórios: `docker compose up -d` e espere o healthcheck.
   - Migrations e seed, se o projeto exigir e ainda não foram aplicadas.
3. **Subir** em segundo plano, com o script do projeto ou o comando descoberto (`npm run dev`, `docker compose up -d`, `python manage.py runserver` etc.).
4. **Confirmar.** Leia o log de boot para pegar a porta efetiva. Se houver rota de saúde (`/health`), chame uma vez. Sem confirmação, não diga que está no ar.
5. **Documentar o que faltava.** Se o README não ensina a rodar, ou o arquivo de regras não tem os comandos e as portas, acrescente a sequência real que funcionou. Se já está correto, não toque. Ao criar `CLAUDE.md` em repositório sem `AGENTS.md` ou `GEMINI.md`, crie os dois com uma linha: `Leia e siga as regras em [CLAUDE.md](./CLAUDE.md).`
6. **Devolver os links.** Termine com a seção "Acesso à aplicação":
   - um link por serviço (ex.: `http://localhost:3000`), com o que abre em cada um;
   - para mobile (React Native, Expo): instruções de teste no dispositivo (QR code do Expo, `npm run android` ou `ios`, URL do Metro);
   - resultado da checagem de saúde, se houve;
   - nomes das chaves do `.env` ainda pendentes;
   - como parar (script `stop`, `docker compose down` ou o processo em segundo plano).

## Quando falha

Leia a última parte do log, corrija a causa (dependência, variável, porta ocupada, serviço fora do ar) e tente de novo uma vez. Porta ocupada por outro processo: informe e pergunte antes de encerrar o processo. Defeito no código do projeto: relate com o trecho do erro; não conserte sem pedido.

## Sem acesso a shell

Entregue a sequência numerada de comandos (dependências, serviços, migrations, start), o conteúdo do `.env` com placeholders e o link esperado.

## Não faça

- Reinstalar dependências, refazer build ou recriar contêineres que já estão atualizados.
- Subir segunda instância de algo que já está rodando.
- Prender a sessão com o servidor em primeiro plano.
- Rodar a suíte de testes, lint ou build de produção como parte de "subir o ambiente".
- Imprimir valor de segredo ou deixar `.env` fora do `.gitignore`.
- Dizer que está no ar sem ler o log ou checar a porta.
- Reescrever README que já ensina a rodar.
