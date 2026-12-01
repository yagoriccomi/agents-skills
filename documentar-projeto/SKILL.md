---
name: documentar-projeto
description: "Gera e atualiza a documentação técnica do projeto. Cobre regras de negócio, arquitetura, manuais do usuário e especificações de API. ACIONAR sempre que o usuário disser: documentar projeto, gerar readme, documentar api, criar swagger, explicar sistema, escrever documentação técnica."
---

# Documentar Projeto

Escreva a documentação que falta para quem chega sem contexto entender e operar a parte do sistema em questão. Documente o que mudou ou o que foi pedido; não reescreva o que já está bom.

## Regras

1. **Escopo é o pedido.** "Documentar a API" é a API. "Documentar esta mudança" é o que a mudança tocou. Documentação do projeto inteiro só quando o pedido for esse ou quando o projeto não tem nenhuma.
2. **Atualize antes de criar.** Leia a documentação existente primeiro (`README.md`, `docs/`, especificação de API, arquivo de regras do projeto: `CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`). Edite o trecho desatualizado no lugar. Arquivo novo só quando o assunto não tem onde morar.
3. **Não duplique.** O que já está no README ou em outro documento recebe link, não cópia. Cada informação mora em um lugar só.
4. **Escreva o porquê.** Decisão, regra de negócio e fluxo. Não repita em prosa o que o código já diz.
5. **Só o que você leu.** Toda afirmação sobre o sistema vem do código ou da configuração. O que não deu para confirmar entra como dúvida no relato, não como fato no documento.
6. **Sem segredo nem dado pessoal.** Configuração sensível aparece só como nome de variável e placeholder (`DATABASE_URL=<sua-url>`). Exemplos com dado fictício, nunca CPF, e-mail ou registro real.
7. **Decisão do projeto tem lugar fixo.** O que os agentes precisam lembrar entre sessões (decisão de arquitetura, regra de negócio, o que ficou de fora) mora no arquivo de regras do projeto ou em ADR, em Markdown curto. Ao enxugar esses arquivos, liste o que sai e confirme antes de cortar.

## O que cada documento cobre

Use a estrutura que o projeto já tem. Sem estrutura prévia, esta é a padrão:

| Documento | Conteúdo | Quando escrever |
|---|---|---|
| `README.md` | O que o sistema faz e para quem, pré-requisitos, instalar, configurar (`.env`), rodar, testar, stack | Não existe, ou a mudança alterou instalação, configuração ou execução |
| `docs/arquitetura.md` | Camadas e responsabilidade de cada uma, onde mora a regra de negócio, decisões e seus motivos | Pedido de arquitetura, ou a mudança criou ou moveu camada ou módulo |
| `docs/fluxo-de-dados.md` | Caminho de uma requisição do cliente ao banco, integrações externas | Pedido, ou fluxo novo |
| `docs/regras-de-negocio.md` | Regras centrais em linguagem que um júnior entende, com o arquivo onde cada uma vive | Pedido, ou a regra mudou |
| `openapi.yaml` (ou o gerador que o projeto usa) | Rotas, verbos, parâmetros, schemas, códigos de status, autenticação, versão | Projeto expõe API HTTP e o pedido ou a mudança envolve rotas |
| Manual do usuário | Passo a passo por tarefa, na linguagem de quem usa, sem termo de código | Só sob pedido |

- **Decisão de arquitetura isolada:** se o projeto usa ADR, registre lá, conforme a skill `domain-modeling` (plugin mattpocock-skills).
- **OpenAPI:** se o framework gera a especificação a partir do código (anotações, decorators), corrija a anotação, não escreva YAML à mão. A especificação precisa bater com as rotas reais: confira cada rota documentada contra o código.
- **Diagrama:** use Mermaid no próprio Markdown quando um fluxo com mais de três passos fica mais claro desenhado.
- **Comentário no código:** só onde o motivo não é óbvio; diga o porquê, não o quê.

## Como escrever

- Título diz o assunto; primeira frase diz para que serve o documento.
- Frase curta, voz ativa, um termo por conceito, o mesmo que o código usa.
- Valor de negócio antes do detalhe técnico.
- Comando em bloco de código, copiável, testado ou tirado dos scripts do projeto (`package.json`, `Makefile`, `docker-compose.yml`).
- Caminho de arquivo real, para o leitor achar o código.
- Idioma da documentação existente; sem ela, português do Brasil.

## Fluxo

1. **Delimitar.** O que foi pedido ou o que mudou (diff, branch, módulo). Pedido vago em projeto grande ("documentar o projeto"): proponha a lista de documentos em poucas linhas e siga; não pergunte o que o código responde.
2. **Ler** a documentação existente e só o código do escopo. Varredura do repositório inteiro só para documentação do projeto inteiro.
3. **Listar as lacunas**: o que falta, o que está errado, o que está duplicado. Sem lacuna, diga isso e pare.
4. **Escrever ou editar** os arquivos, com links entre eles em vez de repetição.
5. **Conferir.** Links e caminhos citados existem; comandos batem com os scripts do projeto; rotas da especificação batem com o código. Não suba a aplicação nem rode testes para documentar; se um comando de instalação é duvidoso, marque como não verificado.
6. **Relatar** em poucas linhas: arquivos criados e alterados, o que cada um cobre, o que não foi verificado e o que você viu desatualizado fora do escopo.

## Não faça

- Reescrever documentação que está correta.
- Copiar para `docs/` o que já está no README, ou o contrário.
- Listar endpoints sem explicar regra e fluxo quando o pedido é explicar o sistema.
- Entregar README que não ensina a instalar, configurar e rodar.
- Deixar especificação de API fora de sincronia com as rotas.
- Inventar comportamento que você não leu no código.
- Escrever valor real de chave, senha ou dado pessoal.
