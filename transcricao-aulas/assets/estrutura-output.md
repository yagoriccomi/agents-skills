# Estrutura de Output da Skill transcricao-aulas

## Árvore de diretório produzida

```
[PASTA_CURSO]/
└── TRANSCRICOES/
    ├── audio_chunks/                              # Áudios extraídos e fatiados (intermediário)
    ├── [Aula N - DATA].txt                        # Transcrição bruta por aula
    ├── transcricao_manifest.json                  # Metadados: aula, chars, duração, provider
    └── base_conhecimento/
        ├── TRANSCRICAO_AULAS_X_Y_completo.md      # Relatório por par de aulas
        ├── TRANSCRICAO_AULAS_Z_W_completo.md
        ├── ...
        ├── SINTESE_COMPLETA_[CURSO].md            # Documento-mestre (organizado por tema)
        ├── VALIDACAO_E_DELTA.md                   # Validação cruzada (opcional)
        ├── PERSONA_[NOME_PROF_1].md               # Persona do especialista 1
        ├── PERSONA_[NOME_PROF_2].md               # Persona do especialista 2
        └── ...
```

## Convenções de nomenclatura

| Tipo | Padrão | Exemplo |
|---|---|---|
| Transcrição bruta | Nome da pasta da aula + .txt | `Aula 3 - 27062025.txt` |
| Áudio extraído | Nome da aula + .mp3 | `Aula 3 - 27062025.mp3` |
| Chunks de áudio | Nome_chunkNNN.mp3 | `Aula 3 - 27062025_chunk001.mp3` |
| Relatório de par | TRANSCRICAO_AULAS_X_Y_completo.md | `TRANSCRICAO_AULAS_3_4_completo.md` |
| Síntese mestre | SINTESE_COMPLETA_[SLUG].md | `SINTESE_COMPLETA_REFORMA_TRIBUTARIA.md` |
| Validação | VALIDACAO_E_DELTA.md | (fixo) |
| Persona | PERSONA_[NOME_UPPER].md | `PERSONA_LUCAS_RIBEIRO.md` |
| Manifest | transcricao_manifest.json | (fixo) |

## Regras
- Nomes de arquivo na base_conhecimento: UPPER_SNAKE_CASE
- Transcrições brutas: preservar nome original da pasta da aula
- Acentos permitidos nos nomes (Windows suporta)
- Sem espaços nos nomes de arquivos .md da base_conhecimento (usar underscore)
