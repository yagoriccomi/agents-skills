# Setup, detecção de estrutura e parâmetros do `transcrever.py`

Detalhe da transcrição (Camada 1). O fluxo e os comandos principais estão no `SKILL.md`.

## Setup inicial (uma vez só)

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

## Detecção automática de estrutura

O script detecta automaticamente:
- **Padrão 1:** Subpastas `Aula N`, `Aula N - DATA`, `Modulo N`, `MÓDULO N`, `Unidade N`
- **Padrão 2:** Subpastas genéricas contendo vídeos + PDFs
- **Padrão 3:** Pasta plana com vídeos numerados
- **Formatos de vídeo:** .ts, .mp4, .mkv, .webm, .avi, .mov
- **Formatos de áudio:** .mp3, .m4a, .wav, .flac
- **Materiais de apoio:** .pdf, .pptx, .xlsx, .docx

## Flags, idempotência e tempo

**Flags importantes:**
- `--dry-run` — apenas mostra o que seria feito (usar antes de transcrever)
- `--force` — reprocessa do zero (sem isso, pula aulas já transcritas)
- `--provider assemblyai` — usar AssemblyAI em vez de Groq
- `--saida [PATH]` — pasta de saída customizada (default: PASTA/TRANSCRICOES)

**Idempotência:** Se o .txt de saída já existe e tem > 0 bytes, a aula é pulada automaticamente. Essencial para retomar após falhas. Usar `--force` para reprocessar.

**Tempo estimado:** 
- Groq: ~5-10 min por hora de vídeo (com rate limit, pode chegar a 30 min)
- AssemblyAI: ~15-30 min por hora de vídeo (upload + processamento)

## Execução em background

Rodar em background se necessário:
```bash
python ~/.gemini/config/skills/transcricao-aulas/scripts/transcrever.py --pasta "[CAMINHO]" --provider groq > transcricao.log 2>&1 &
```

## Referência rápida

| Comando | O que faz |
|---|---|
| `--dry-run` | Mostra estrutura detectada sem transcrever |
| `--force` | Reprocessa tudo (ignora .txt existentes) |
| `--provider groq` | Usa Groq Whisper (default, mais barato) |
| `--provider assemblyai` | Usa AssemblyAI (melhor qualidade PT-BR) |
| `--idioma pt` | Português (default) |
| `--idioma en` | Inglês |
| `--chunk-mb 20` | Tamanho dos chunks de áudio em MB (Groq) |
