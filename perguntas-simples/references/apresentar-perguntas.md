# Apresentar as perguntas

Detalhe da seção 4 do `SKILL.md` da skill `perguntas-simples`: a ferramenta nativa de perguntas por plataforma, o formato Markdown e um exemplo. As seções citadas ("seção N") são as do `SKILL.md`.

## Com ou sem a ferramenta nativa

- **Com a ferramenta nativa de perguntas da plataforma** (a que mostra opções clicáveis), use-a. Em qualquer plataforma valem as mesmas regras:
  - a alternativa recomendada vem **primeiro** e marcada como recomendada;
  - o impacto vai junto de cada opção, no campo de descrição quando existir, senão no próprio texto da opção;
  - o peso abre a pergunta: `[Bloqueante]`, `[Importante]`, `[Detalhe]`;
  - a ferramenta já oferece "Outro" sozinha: não gaste uma alternativa com isso;
  - havendo limite de perguntas por chamada, encadeie quantas chamadas a fronteira pedir, uma atrás da outra, agrupadas por tema e sem texto entre elas.

  | Plataforma | Ferramenta | O que muda |
  |---|---|---|
  | Claude Code e OpenClaude | `AskUserQuestion` | Até 4 perguntas por chamada. Sufixo "(Recomendado)" na primeira opção; `header` é o tema em até 12 caracteres; `description` de cada opção carrega o impacto. |
  | Antigravity | `ask_question` | Array `questions`, cada item com `question`, `options` e, se couber, `is_multi_select`. Prefixo `(Recommended)` na primeira opção; o impacto vai no texto da opção. |
  | Codex | `request_user_input` | Siga os campos e o limite por chamada que a definição da ferramenta mostrar; aplique as regras acima. |

  **Ferramenta adiada não é ferramenta ausente.** Se o nome dela aparece só na lista de ferramentas adiadas (deferred tools), carregue o schema antes: `ToolSearch` com `select:AskUserQuestion` (ou o nome da plataforma) e chame em seguida. Nunca conclua que a ferramenta falta sem ter tentado carregá-la.

  Se a chamada da ferramenta falhar ou for recusada, não insista: use o formato Markdown.
- **Sem a ferramenta** (modo loop, agente em segundo plano, ou o nome dela não aparece em lugar nenhum nem o `ToolSearch` a encontra), use o formato Markdown abaixo na própria mensagem e pare esperando a resposta. Pergunta escrita no chat com a ferramenta disponível é erro.

## Formato Markdown (quando não há ferramenta)

```markdown
**Recapitulando o que já entendi:** <2 a 5 linhas>

## Sobre <tema>

**1. [Importante] <Pergunta de uma decisão só, em linguagem do dia a dia>**

*(<contexto em uma linha: como é hoje / por que virou dúvida>)*

- **A)** <alternativa> — **(recomendado)**: <porquê em uma linha>
  <impacto para o negócio>
- **B)** <alternativa>
  <impacto>
- **C)** <alternativa>
  <impacto>

> Se não souber alguma, responda "não sei": eu fico com a recomendada e registro como premissa.
```

## Exemplo de pergunta boa

> **[Importante] Quando o aluno já tiver uma aula reservada, o que acontece se ele tentar reservar outra no mesmo horário?**
> *(Hoje o sistema deixa criar as duas.)*
> - **A)** Bloquear e avisar "você já tem uma aula nesse horário" — **(recomendado)**: evita cobrança em dobro. Leva meio dia.
> - **B)** Deixar criar e resolver no relatório mensal. Rápido de fazer, mas alguém confere à mão todo mês.
> - **C)** Trocar automaticamente a antiga pela nova. Confortável para o aluno, mas mexe no cálculo do plano e leva dois dias.
