# Personas a partir das histórias da spec

Uma persona é o papel "X" de uma história "Como X, quero Y, para Z". O código não inventa persona; ele só **confirma permissões** (o que aquele papel pode abrir e mexer). O objetivo desta etapa é perguntar: **a pessoa consegue o que veio fazer?** Não: "o botão clica?".

Base: pesquisa de 15/11/2026 (`~/pesquisas/pesquisa-agente-persona-aceitacao-2026-11-15.md`). Persona sintética conclui tarefa mais do que gente de verdade e acha menos pontos de atrito, então o veredito dela é um achado a conferir, nunca a palavra final.

## De onde vêm as personas

1. Leia a seção **User Stories** da spec (formato "Como X, quero Y, para Z"). Cada história tem o número que a spec lhe deu (H1, H2...).
2. Leia a seção **Jornadas** da spec, se existir (J1, J2... com os números das histórias). Ela agrupa as histórias; o teste e2e é por jornada. **Spec sem essa seção: o plugin agrupa por conta própria, por objetivo** (veja "Spec sem Jornadas" abaixo) e registra o agrupamento.
3. Agrupe as histórias pelo papel X, normalizando ("vendedor novo" e "vendedor" podem ser a mesma persona com contexto diferente: registre o contexto, ex.: "sem nenhum cliente ainda", como **estado inicial** da história, não como persona nova).
4. **Persona = papel.** Uma ficha por papel. "Vendedor no celular" é a persona vendedor com a história marcada para viewport de celular.
5. Papel que aparece só numa história: continua sendo persona (uma ficha curta).
6. Visitante anônimo (sem login) só vira persona se a spec tiver história para ele. Não se inventa persona de visitante "porque sempre tem".

## O que o código confirma (e só isso)

Para cada papel, abra o que `discover-routes` achou e responda, com arquivo e linha:

- Quais páginas a persona alcança e quais ela não deveria (rota protegida, dado por `userId`).
- Se o código distingue esse papel de outro. No template não há papéis: todo logado é igual. Registre "sem distinção de papel no código" e siga.
- Se uma história pressupõe permissão que o código não dá (ex.: "o gerente vê tudo" e não existe gerente): é uma divergência spec x código. Vai para o relatório como achado, gravidade alta, para decidir (spec errada ou código faltando).

## Ficha da persona (`personas.json`)

O formato está em `system_files/Esquemas.md` (esquema 1), e **só lá**. Resumo do que importa aqui:

- `id` do papel (`vendedor`), `perfil_padrao` e `conta_de_teste.email` (já com o timestamp resolvido).
- Cada história leva `jornadas` (**lista**: uma história pode estar em mais de uma jornada), `tipo`, `salva_dado`, `risco_para_impaciente`, `estado_inicial`, `viewport`.
- `tipo`: `funcional`, `conferencia_visual`, `teste_proprio` (a spec manda para teste de servidor ou de unidade; o /qa confere se existe e passa, e **se não existe, a história vira pendência do ticket**: qual teste falta) ou `nao_testavel` (não dá para julgar pela tela por desenho, com o motivo, ex.: depende de salvar).
- **Sem referência de código.** O agente que faz a persona não lê código; `arquivo:linha` fica em `codigo.json`, que só o orquestrador abre.

## Spec sem Jornadas

Sem a seção "Jornadas", o plugin agrupa as histórias **por objetivo da pessoa**, não por tela:

1. Junte as histórias que pertencem ao mesmo objetivo ("começar a usar", "tocar o dia a dia", "corrigir erro", "sair"). Uma história pode entrar em duas jornadas.
2. A história de **sair** fica numa jornada própria, a **última** (ela encerra a sessão).
3. Numere `J1`, `J2`... na ordem do objetivo e marque cada uma com `origem: "plugin"` em `personas.json`; registre em `agrupamento` (`origem: "plugin"`, `motivo` com o critério).
4. O relatório diz, em uma linha, que a spec não tem a seção e que o agrupamento é do plugin (`ReportFormat.md`). O e2e é por jornada do mesmo jeito.

## Perfis de comportamento

O perfil muda **como** a persona age, não o que ela quer. Quatro perfis:

| Perfil | Age assim | O que costuma expor |
|---|---|---|
| `metodico` | Espera a página carregar, lê, preenche tudo, confere o resultado | O caminho feliz: se falha aqui, é defeito de verdade |
| `impaciente` | Clica assim que o botão aparece, não lê rótulo, clica de novo se nada muda, envia incompleto, sai da página se demora | Falta de estado de carregando, botão sem trava (envio duplicado), validação só no servidor |
| `explorador` | Foge do caminho: texto longo, emoji, aspas, nome sem espaço, voltar do navegador, digita a URL, abre o detalhe de outro `id` | Erro sem tratamento, dado de outra conta, estado vazio quebrado |
| `confuso` | Entra na seção errada primeiro, lê o rótulo ao pé da letra, usa o "voltar", desiste fácil | Rótulo ambíguo, beco sem saída, falta de caminho de volta |

### Modo econômico (padrão) e `--completo`

**Padrão: uma persona e um perfil por jornada, o metódico** (`perfil_padrao`). O **impaciente** roda só nas histórias com `risco_para_impaciente.sim`: formulário, envio, ou navegação que pode quebrar (voltar, recarregar no meio, clique repetido). O resto das histórias não repete.

Troque o perfil padrão por `explorador` ou `confuso` quando a história pedir ("mensagem clara quando erro" pede explorador; "não ficar perdido" pede confuso).

**`--completo`** (o modo das provas, mais caro): cada persona nos **dois perfis em todas** as histórias, e o verificador confere tudo (`commands/qa.md`).

A pesquisa de origem ("sempre dois perfis, um impaciente") continua valendo como pergunta: o que o impaciente expõe (envio duplicado, falta de "carregando", validação só no servidor) está sempre coberto onde existe risco; o custo de rodá-lo em tela de leitura não se paga.

### Como o perfil entra no agente

O agente recebe um parágrafo curto, em segunda pessoa, com **restrições concretas** e o objetivo, sem passos:

> Você é a Marina, vendedora, 38 anos, usa o computador do trabalho. Você tem pressa e não lê textos de ajuda. Você quer ver quantos clientes tem e achar a Carla pela busca. Se um botão não responder em dois segundos, você clica de novo.

Persona curta: nome, papel, ritmo, uma restrição, o objetivo. Parágrafo comprido de biografia não melhora o teste.

## Objetivo, não passos

A história vira "você quer X". **Nunca** entregue "clique em Novo cliente, preencha nome...". Quem decide o caminho é o agente: se o caminho que a tela oferece é difícil de achar, isso é o achado. A única coisa dada é o ponto de partida (estado inicial) e a conta de teste.

## Resultado por história

Os valores e o formato estão em `Esquemas.md` (esquema 2). Em palavras:

| Resultado | Quando |
|---|---|
| **conseguiu** | Chegou ao objetivo sem tropeçar, com prova (ver `TravasDeConfianca.md`) e asserções `ok` |
| **conseguiu com dificuldade** | Chegou, mas tropeçou. Diga **qual** (rótulo, não achou o botão, mensagem confusa, precisou de três tentativas) |
| **cumprida, mas a asserção falhou** | A pessoa chegou onde queria, mas uma asserção deu `ok: false`. O agente não a muda; diz qual e por quê no `motivo`; o verificador decide |
| **não conseguiu** | Não chegou, ou chegou ao resultado errado |
| **bloqueado** | Não deu para julgar: login falhou, sessão morta, servidor caiu. Não é falha da história |
| **não testável por desenho** | Não é julgável nesta rodada por desenho (ex.: depende de salvar), com motivo. Não rodou de propósito |
| **defeito do plugin** | Quem falhou foi o plugin (lib, esquema, instrução), com o motivo |

Cada resultado tem captura, o que apareceu na tela e, quando a história mexe em dado, a prova de que **continua salvo depois de recarregar**.

## Exemplo de perfis x história

| História | Impaciente tenta | Explorador tenta |
|---|---|---|
| H4 adicionar cliente | Clicar "Salvar" duas vezes seguidas | Nome com 300 letras, e-mail `a@b`, aspas e emoji |
| H6 buscar | Digitar e apertar Enter antes da lista carregar | Busca só com espaços, com `%`, com acento trocado |
| H8 apagar | Clicar "Apagar" e logo "Confirmar" sem ler | Apagar e apertar voltar do navegador |
