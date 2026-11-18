---
name: transcricao-aulas
description: >
  Pipeline completo de transcrição e análise de cursos em vídeo.
  Extrai áudio, transcreve via AssemblyAI ou Groq Whisper, analisa
  por pares de aulas cruzando com PDFs/slides, consolida em síntese
  mestre por tema, opcionalmente valida com fontes externas, e gera
  personas dos especialistas com playbooks de execução.

  ACIONAR SEMPRE QUE o usuário mencionar: "transcrever aulas",
  "transcrever curso", "montar base de conhecimento do curso",
  "analisar aulas", "pipeline de transcrição", "curso em vídeo",
  "aulas gravadas", "base de conhecimento do curso",
  "síntese mestre do curso", "analisar curso com agentes",
  "transcrever com AssemblyAI", "transcrever com Groq",
  "clonar especialista", "gerar persona de professor",
  "extrair playbooks de curso", ou qualquer pedido que envolva
  processar vídeos de aulas/cursos em texto estruturado.
---

# Skill: Transcrição e Análise de Cursos em Vídeo

## 1. O QUE ESTA SKILL FAZ

Pipeline de 5 camadas que transforma vídeos de aulas em uma base de conhecimento completa:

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

## 2. SETUP INICIAL (uma vez só)

### API Keys — configurar via variáveis de ambiente do Windows

```cmd
setx ASSEMBLYAI_API_KEY "sua_chave_assemblyai"
setx GROQ_API_KEY "sua_chave_groq"
```

Após executar `setx`, feche e reabra o terminal para que as variáveis sejam carregadas.

**Override por projeto:** criar `.env` na pasta do curso com `GROQ_API_KEY=xxx` — sobrescreve a variável do sistema apenas para aquele projeto.

**Prioridade:** variáveis de ambiente do Windows (setx) → .env na pasta do curso → .env na pasta do script.

### Dependências

- Python 3.10+ (já instalado)
- ffmpeg (já instalado)
- `pip install groq requests` (se usar Groq/AssemblyAI)

## 3. COLETA DE PARÂMETROS

Ao ser ativada, a skill DEVE perguntar ao usuário (não adivinhar):

1. **Caminho da pasta do curso** (obrigatório) — ex: `C:\Users\Diego\Downloads\Cursos\PIS COFINS`
2. **Nome do curso** (obrigatório) — ex: "Formação PIS/COFINS — Flávia Chereghini"
3. **Provider de transcrição** — `groq` (default, mais barato) ou `assemblyai` (melhor qualidade)
4. **Agrupamento de aulas** — pares (default), trios ou individual
5. **Executar validação cruzada?** — sim/não (default: não)
6. **Gerar personas dos especialistas?** — sim/não (default: sim)

## 4. DETECÇÃO AUTOMÁTICA DE ESTRUTURA

Antes de transcrever, executar em modo dry-run para confirmar com o usuário (use o caminho da pasta desta skill — `~/.gemini/config/skills/transcricao-aulas` no Antigravity ou `~/.claude/skills/transcricao-aulas` no Claude Code):

```bash
python ~/.gemini/config/skills/transcricao-aulas/scripts/transcrever.py --pasta "[CAMINHO]" --dry-run
# (ou ~/.claude/skills/transcricao-aulas/scripts/transcrever.py)
```

O script detecta automaticamente:
- **Padrão 1:** Subpastas `Aula N`, `Aula N - DATA`, `Modulo N`, `MÓDULO N`, `Unidade N`
- **Padrão 2:** Subpastas genéricas contendo vídeos + PDFs
- **Padrão 3:** Pasta plana com vídeos numerados
- **Formatos de vídeo:** .ts, .mp4, .mkv, .webm, .avi, .mov
- **Formatos de áudio:** .mp3, .m4a, .wav, .flac
- **Materiais de apoio:** .pdf, .pptx, .xlsx, .docx

Confirmar o mapeamento com o usuário antes de prosseguir.

## 5. CAMADA 1 — TRANSCRIÇÃO

Executar o script de transcrição (em `~/.gemini/config/skills/transcricao-aulas/scripts/transcrever.py` ou `~/.claude/skills/transcricao-aulas/scripts/transcrever.py`):

```bash
python ~/.gemini/config/skills/transcricao-aulas/scripts/transcrever.py \
  --pasta "[CAMINHO_CURSO]" \
  --provider groq \
  --idioma pt
```

**Flags importantes:**
- `--dry-run` — apenas mostra o que seria feito (usar antes de transcrever)
- `--force` — reprocessa do zero (sem isso, pula aulas já transcritas)
- `--provider assemblyai` — usar AssemblyAI em vez de Groq
- `--saida [PATH]` — pasta de saída customizada (default: PASTA/TRANSCRICOES)

**Idempotência:** Se o .txt de saída já existe e tem > 0 bytes, a aula é pulada automaticamente. Essencial para retomar após falhas. Usar `--force` para reprocessar.

**Output:** Um `.txt` por aula em `TRANSCRICOES/` + `transcricao_manifest.json` com metadados.

**Tempo estimado:** 
- Groq: ~5-10 min por hora de vídeo (com rate limit, pode chegar a 30 min)
- AssemblyAI: ~15-30 min por hora de vídeo (upload + processamento)

Rodar em background se necessário:
```bash
python ~/.gemini/config/skills/transcricao-aulas/scripts/transcrever.py --pasta "[CAMINHO]" --provider groq > transcricao.log 2>&1 &
```

## 6. LEITURA DE TRANSCRIÇÕES BRUTAS — REGRA CRÍTICA

⚠️ **Os .txt gerados são UMA ÚNICA LINHA contínua (84K-330K caracteres, sem newlines).** Ferramentas de leitura por linha (`read_file` no Antigravity ou `Read` no Claude Code) NÃO funcionam bem com esses arquivos.

**SEMPRE usar Python via terminal (`run_command` / `Bash`) para ler:**

```bash
python -c "
import sys; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
t = open(r'[PATH_DO_TXT]', encoding='utf-8').read()
print(f'Total: {len(t)} chars')
print(t[0:15000])
"
```

Repetir com `t[15000:30000]`, `t[30000:45000]`, etc. até cobrir todo o arquivo. Blocos de 15000 caracteres são o ideal (cabem no contexto sem truncar).

Para salvar um bloco em arquivo temporário (quando o output é grande demais para o terminal):
```bash
python -c "
import sys; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
t = open(r'[PATH]', encoding='utf-8').read()
open(r'[PATH_TEMP]', 'w', encoding='utf-8').write(t[0:60000])
"
```

## 7. CAMADA 2 — ANÁLISE POR PARES (AGENTES PARALELOS)

### Orquestração via Subagentes (`invoke_subagent` no Antigravity / `Agent` no Claude Code)

Para cada par de aulas, lançar um subagente em segundo plano. Os subagentes podem rodar em paralelo (até 4 simultaneamente).

**Passo a passo:**

1. Ler o template em `assets/prompt-analise-par.md` desta skill (`~/.gemini/config/skills/transcricao-aulas/assets/prompt-analise-par.md` ou `~/.claude/skills/transcricao-aulas/assets/prompt-analise-par.md`)
2. Substituir os placeholders ({NOME_CURSO}, {AULA_NUM_1}, etc.) com os dados reais
3. Lançar um subagente para cada par de aulas:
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

4. Cada agente deve:
   - Ler a transcrição bruta via Python slicing (conforme seção 6)
   - Ler os PDFs correspondentes via `read_file` (Antigravity) ou `Read` (Claude Code)
   - Cruzar transcrição × PDFs para identificar insights exclusivos
   - Salvar o relatório em `TRANSCRICOES/base_conhecimento/TRANSCRICAO_AULAS_X_Y_completo.md`

5. Aguardar todos os agentes completarem antes de prosseguir para a Camada 3

**Se um agente falhar** (timeout, permissão negada, arquivo grande demais):
- Ler a transcrição manualmente via Python slicing no contexto principal
- Criar o relatório diretamente (sem delegação)
- Documentar o problema para ajuste futuro

### Output
Um arquivo `TRANSCRICAO_AULAS_X_Y_completo.md` por par de aulas na pasta `base_conhecimento/`.

## 8. CAMADA 3 — SÍNTESE MESTRE

Após todos os relatórios de pares estarem prontos:

1. Ler o template em `assets/prompt-sintese.md` desta skill
2. Substituir placeholders
3. Lançar UM subagente (ou fazer diretamente) que:
   - Lê todos os `TRANSCRICAO_AULAS_*_completo.md`
   - Organiza por TEMA (não por aula)
   - Produz `SINTESE_COMPLETA_[CURSO].md`

**Regra:** A síntese deve conter 100% da informação dos relatórios individuais, reorganizada tematicamente. Nenhum dado pode ser perdido na consolidação.

## 9. CAMADA 4 — VALIDAÇÃO CRUZADA (OPCIONAL)

Se o usuário solicitou:

1. Ler o template em `assets/prompt-validacao.md` desta skill
2. Lançar um subagente que:
   - Lê a síntese mestre
   - Usa `search_web` (Antigravity) ou `WebSearch` (Claude Code) para buscar fontes oficiais atualizadas
   - Compara cada afirmação da síntese com a fonte oficial
   - Produz `VALIDACAO_E_DELTA.md` com validações, correções, lacunas e alertas

## 10. CAMADA 5 — PERSONAS DOS ESPECIALISTAS (AGENTE BIÓGRAFO)

Para cada professor/especialista identificado no curso:

1. Ler o template em `assets/prompt-biografo.md` desta skill
2. Identificar em quais aulas o especialista aparece (pelo manifest ou pelas transcrições)
3. Lançar um agente por especialista que:
   - Lê TODAS as transcrições em que o especialista aparece
   - Extrai perfil, estilo, posicionamentos, heurísticas, vocabulário
   - Identifica PLAYBOOKS DE EXECUÇÃO — momentos de "como se faz", "passo a passo", "quando chega isso eu faço assim"
   - Produz `PERSONA_[NOME_UPPER].md`

**Cada persona deve ter no mínimo:**
- Perfil profissional completo
- Estilo de comunicação
- Posicionamentos técnicos com opinião explícita
- Heurísticas no formato "sempre que X, então Y"
- Playbooks de execução com inputs, sequência, red flags e entregável

## 11. RESUMO DOS OUTPUTS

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

## 12. REFERÊNCIA RÁPIDA

| Comando | O que faz |
|---|---|
| `--dry-run` | Mostra estrutura detectada sem transcrever |
| `--force` | Reprocessa tudo (ignora .txt existentes) |
| `--provider groq` | Usa Groq Whisper (default, mais barato) |
| `--provider assemblyai` | Usa AssemblyAI (melhor qualidade PT-BR) |
| `--idioma pt` | Português (default) |
| `--idioma en` | Inglês |
| `--chunk-mb 20` | Tamanho dos chunks de áudio em MB (Groq) |
