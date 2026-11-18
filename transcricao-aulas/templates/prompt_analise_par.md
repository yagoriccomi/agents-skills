# INSTRUÇÃO: Análise Completa de Par de Aulas

## Contexto
- **Curso:** {NOME_CURSO}
- **Aulas:** {AULA_NUM_1} e {AULA_NUM_2}
- **Professor(es):** {PROFESSOR_1}, {PROFESSOR_2}
- **Data(s):** {DATA_1}, {DATA_2}

## Material disponível
- Transcrição(ões): {LISTA_TRANSCRICOES}
- Slides/PDFs: {LISTA_PDFS}

## COMO LER AS TRANSCRIÇÕES BRUTAS

Os .txt são uma ÚNICA LINHA contínua (sem newlines), com 84K-330K caracteres. Ferramentas de leitura por linha (`read_file` / `Read`) NÃO funcionam bem. Use SEMPRE Python via terminal (`run_command` / `Bash`):

```bash
python -c "
import sys; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
t = open(r'{PATH_TXT}', encoding='utf-8').read()
print(f'Total: {len(t)} chars')
print(t[0:15000])
"
```

Repita com `t[15000:30000]`, `t[30000:45000]`, etc. até cobrir todo o arquivo.

## Formato de saída obrigatório

Produzir UM arquivo markdown com a seguinte estrutura EXATA:

```markdown
# RELATÓRIO COMPLETO — AULAS {AULA_NUM_1} E {AULA_NUM_2} (TRANSCRIÇÃO)
## {NOME_CURSO}
```

### Seções obrigatórias (nesta ordem):

1. **RESUMO EXECUTIVO** — Para cada aula: professor, tema, objetivo em 2-3 frases, mensagem central entre aspas

2. **CONCEITOS TÉCNICOS EXPLICADOS VERBALMENTE** — Conceitos que o professor EXPLICOU com suas próprias palavras (não como está na lei/slide). Incluir: nome do conceito como H3, explicação como foi dita, dispositivo legal se mencionado, exemplo se dado

3. **EXEMPLOS PRÁTICOS E CASOS REAIS** — Cada exemplo como H3 numerado (Ex. 1, Ex. 2...). Incluir TODOS os números mencionados. Se o professor fez contas na aula, reproduzir as contas completas com valores

4. **Q&A — PERGUNTAS E RESPOSTAS** — Perguntas feitas pelo chat/plateia e respostas do professor. Formato: **P:** / **R:** Se o nome de quem perguntou foi mencionado, incluir

5. **PONTOS DE ATENÇÃO E ALERTAS CRÍTICOS** — Tudo que o professor disse com ênfase de alerta, urgência ou "cuidado com isso". Formato de lista com **ALERTA N**

6. **INSIGHTS EXCLUSIVOS (ditos verbalmente, não estavam nos slides)** — Informações que aparecem APENAS na transcrição e NÃO nos slides/PDFs. Cruzar transcrição × material de apoio para identificar. Esta seção é o maior valor do relatório.

7. **CITAÇÕES MARCANTES** — Frases exatas do professor entre aspas `> "..."`, com atribuição

8. **SÍNTESE COMPARATIVA ENTRE AS AULAS DO PAR** — Tabela conectando temas das duas aulas: o que se complementa, o que evolui, o que diverge

## Regras de qualidade
- NUNCA inventar conteúdo que não está na transcrição
- Números exatos como mencionados (não arredondar)
- Se algo não ficou claro na transcrição, marcar como [INAUDÍVEL] ou [TRECHO INCERTO]
- Extensão mínima: 3000 palavras por par de aulas
- Se a transcrição tiver nomes de alunos que fizeram perguntas, incluir

## Salvar em
`{PATH_OUTPUT}/TRANSCRICAO_AULAS_{AULA_NUM_1}_{AULA_NUM_2}_completo.md`
