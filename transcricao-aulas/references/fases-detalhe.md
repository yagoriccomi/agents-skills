# Detalhe das fases de análise

Complementa o fluxo do `SKILL.md`: diagrama, leitura em arquivo temporário, chamada e tarefas dos subagentes, falhas, conteúdo mínimo da persona e resumo final.

## Diagrama das 5 camadas

```
VÍDEOS + PDFs (entrada)
    ↓
[Camada 1] Transcrição automática (Python + ffmpeg + AssemblyAI/Groq)
    ↓
[Camada 2] Análise por pares de aulas (agentes paralelos cruzando com PDFs)
    ↓
[Camada 3] Síntese mestre organizada por tema (agente consolidador)
    ↓
[Camada 4] Validação cruzada com fontes oficiais (agente validador — opcional)
    ↓
[Camada 5] Personas dos especialistas com playbooks (agente biógrafo)
    ↓
BASE DE CONHECIMENTO COMPLETA (saída)
```

## Leitura — salvar bloco em arquivo temporário

Para salvar um bloco em arquivo temporário (quando o output é grande demais para o terminal):
```bash
python -c "
import sys; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
t = open(r'[PATH]', encoding='utf-8').read()
open(r'[PATH_TEMP]', 'w', encoding='utf-8').write(t[0:60000])
"
```

## Camada 2 — chamada do subagente (passo 3)

### Orquestração via Subagentes (`invoke_subagent` no Antigravity / `Agent` no Claude Code)

   - **No Antigravity (Gemini ou Claude):**
     ```
     invoke_subagent({
       TypeName: "self",
       Role: "Análise Aulas 1 e 2 — [NOME_CURSO]",
       Prompt: "[template preenchido + instruções de leitura dos .txt + paths dos PDFs]"
     })
     ```
   - **No Claude Code:**
     ```
     Agent({
       description: "Análise Aulas 1 e 2 — [NOME_CURSO]",
       prompt: "[template preenchido + instruções de leitura dos .txt + paths dos PDFs]",
       run_in_background: true
     })
     ```

## Camada 2 — o que cada agente faz (passo 4)

4. Cada agente deve:
   - Ler a transcrição bruta via Python slicing (conforme a regra de leitura de transcrições brutas do `SKILL.md`)
   - Ler os PDFs correspondentes via `read_file` (Antigravity) ou `Read` (Claude Code)
   - Cruzar transcrição × PDFs para identificar insights exclusivos
   - Salvar o relatório em `TRANSCRICOES/base_conhecimento/TRANSCRICAO_AULAS_X_Y_completo.md`

### Output
Um arquivo `TRANSCRICAO_AULAS_X_Y_completo.md` por par de aulas na pasta `base_conhecimento/`.

## Camada 2 — falha de agente

**Se um agente falhar** (timeout, permissão negada, arquivo grande demais):
- Ler a transcrição manualmente via Python slicing no contexto principal
- Criar o relatório diretamente (sem delegação)
- Documentar o problema para ajuste futuro

## Camada 4 — o que o agente validador faz (passo 2)

   - Lê a síntese mestre
   - Usa `search_web` (Antigravity) ou `WebSearch` (Claude Code) para buscar fontes oficiais atualizadas
   - Compara cada afirmação da síntese com a fonte oficial
   - Produz `VALIDACAO_E_DELTA.md` com validações, correções, lacunas e alertas

## Camada 5 — o que o agente biógrafo faz (passo 3)

   - Lê TODAS as transcrições em que o especialista aparece
   - Extrai perfil, estilo, posicionamentos, heurísticas, vocabulário
   - Identifica PLAYBOOKS DE EXECUÇÃO — momentos de "como se faz", "passo a passo", "quando chega isso eu faço assim"
   - Produz `PERSONA_[NOME_UPPER].md`

## Camada 5 — conteúdo mínimo da persona

**Cada persona deve ter no mínimo:**
- Perfil profissional completo
- Estilo de comunicação
- Posicionamentos técnicos com opinião explícita
- Heurísticas no formato "sempre que X, então Y"
- Playbooks de execução com inputs, sequência, red flags e entregável

## Resumo dos outputs

Ao final do pipeline, apresentar ao usuário:

```
✓ Pipeline concluído para: [NOME_CURSO]
✓ [N] aulas transcritas ([X] caracteres totais)
✓ [N/2] relatórios de análise
✓ 1 síntese mestre
✓ [0 ou 1] validação cruzada
✓ [N] personas de especialistas

Arquivos em: [PASTA]/TRANSCRICOES/base_conhecimento/

Próximos passos sugeridos:
- Abrir no Obsidian: apontar vault para a pasta base_conhecimento
- Gerar apresentação: usar Gamma com a síntese mestre como input
- Construir ferramenta: usar os playbooks como motor de regras
```
