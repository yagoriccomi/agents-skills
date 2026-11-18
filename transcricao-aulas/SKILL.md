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

Pipeline de 5 camadas que transforma vídeos de aulas em uma base de conhecimento completa:

O diagrama das camadas está em `references/fases-detalhe.md`: leia quando precisar da visão geral ou for explicar o pipeline ao usuário.

## Regras de todo uso

### Coleta de parâmetros

Ao ser ativada, a skill DEVE perguntar ao usuário (não adivinhar):

1. **Caminho da pasta do curso** (obrigatório) — ex: `C:\Users\Diego\Downloads\Cursos\PIS COFINS`
2. **Nome do curso** (obrigatório) — ex: "Formação PIS/COFINS — Flávia Chereghini"
3. **Provider de transcrição** — `groq` (default, mais barato) ou `assemblyai` (melhor qualidade)
4. **Agrupamento de aulas** — pares (default), trios ou individual
5. **Executar validação cruzada?** — sim/não (default: não)
6. **Gerar personas dos especialistas?** — sim/não (default: sim)

### Leitura de transcrições brutas — regra crítica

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

### Quando ler as referências

- Leia `references/setup-e-parametros.md` quando: for a primeira execução na máquina ou faltar API key/dependência; o dry-run não reconhecer a pasta ou houver dúvida de formato aceito; precisar de flag fora dos comandos abaixo (`--force`, `--provider assemblyai`, `--saida`, `--idioma en`, `--chunk-mb`); for retomar transcrição interrompida, estimar tempo ou rodar em background.
- Leia `references/fases-detalhe.md` quando: o output de um bloco da transcrição for grande demais para o terminal; e nos pontos indicados no fluxo.

## Fluxo

### Detecção automática de estrutura (dry-run)

Antes de transcrever, executar em modo dry-run para confirmar com o usuário (use o caminho da pasta desta skill — `~/.gemini/config/skills/transcricao-aulas` no Antigravity ou `~/.claude/skills/transcricao-aulas` no Claude Code):

```bash
python ~/.gemini/config/skills/transcricao-aulas/scripts/transcrever.py --pasta "[CAMINHO]" --dry-run
# (ou ~/.claude/skills/transcricao-aulas/scripts/transcrever.py)
```

Confirmar o mapeamento com o usuário antes de prosseguir.

### Camada 1 — Transcrição

Executar o script de transcrição (em `~/.gemini/config/skills/transcricao-aulas/scripts/transcrever.py` ou `~/.claude/skills/transcricao-aulas/scripts/transcrever.py`):

```bash
python ~/.gemini/config/skills/transcricao-aulas/scripts/transcrever.py \
  --pasta "[CAMINHO_CURSO]" \
  --provider groq \
  --idioma pt
```

**Output:** Um `.txt` por aula em `TRANSCRICOES/` + `transcricao_manifest.json` com metadados.

### Camada 2 — Análise por pares (agentes paralelos)

Para cada par de aulas, lançar um subagente em segundo plano. Os subagentes podem rodar em paralelo (até 4 simultaneamente).

1. Ler o template em `assets/prompt-analise-par.md` desta skill (`~/.gemini/config/skills/transcricao-aulas/assets/prompt-analise-par.md` ou `~/.claude/skills/transcricao-aulas/assets/prompt-analise-par.md`)
2. Substituir os placeholders ({NOME_CURSO}, {AULA_NUM_1}, etc.) com os dados reais
3. Lançar um subagente para cada par de aulas:
   - Chamada exata no Antigravity (`invoke_subagent`) e no Claude Code (`Agent`): leia `references/fases-detalhe.md` antes de lançar o primeiro subagente.
4. O que cada agente deve fazer e onde salvar o relatório: mesma referência, lida no passo 3.
5. Aguardar todos os agentes completarem antes de prosseguir para a Camada 3

Leia `references/fases-detalhe.md` quando um agente falhar (timeout, permissão negada, arquivo grande demais).

### Camada 3 — Síntese mestre

Após todos os relatórios de pares estarem prontos:

1. Ler o template em `assets/prompt-sintese.md` desta skill
2. Substituir placeholders
3. Lançar UM subagente (ou fazer diretamente) que:
   - Lê todos os `TRANSCRICAO_AULAS_*_completo.md`
   - Organiza por TEMA (não por aula)
   - Produz `SINTESE_COMPLETA_[CURSO].md`

**Regra:** A síntese deve conter 100% da informação dos relatórios individuais, reorganizada tematicamente. Nenhum dado pode ser perdido na consolidação.

### Camada 4 — Validação cruzada (opcional)

Se o usuário solicitou:

1. Ler o template em `assets/prompt-validacao.md` desta skill
2. Lançar um subagente que:
   - O que o validador lê, busca, compara e produz: leia `references/fases-detalhe.md` antes de lançá-lo.

### Camada 5 — Personas dos especialistas (agente biógrafo)

Para cada professor/especialista identificado no curso:

1. Ler o template em `assets/prompt-biografo.md` desta skill
2. Identificar em quais aulas o especialista aparece (pelo manifest ou pelas transcrições)
3. Lançar um agente por especialista que:
   - O que o biógrafo lê, extrai e produz, e o conteúdo mínimo obrigatório de cada persona: leia `references/fases-detalhe.md` antes de lançá-lo.

### Fechamento

Leia `references/fases-detalhe.md` ao concluir a última camada: traz o formato exato do resumo dos outputs a apresentar ao usuário.
