# INSTRUÇÃO: Validação Cruzada e Delta

## Contexto
- **Curso:** {NOME_CURSO}
- **Síntese a validar:** {PATH_SINTESE}
- **Área de conhecimento:** {AREA}

## Objetivo
Cruzar a síntese com fontes oficiais atualizadas (`search_web` no Antigravity ou `WebSearch` no Claude Code) para validar, corrigir e enriquecer.

## Formato de saída

```markdown
# VALIDAÇÃO E DELTA — {NOME_CURSO_UPPER}
## Documento de Refinamento
```

### SEÇÃO 1 — VALIDAÇÕES (o que a síntese disse e fontes oficiais CONFIRMAM)
Para cada afirmação importante confirmada:
- **V-01 — [Título]**
- O que a síntese diz
- Fonte oficial que confirma (artigo, norma, decisão)
- Status: VALIDADO INTEGRALMENTE ou PARCIALMENTE

### SEÇÃO 2 — CORREÇÕES (o que a síntese disse MAS fontes oficiais divergem)
Para cada discrepância:
- **C-01 — [Título]**
- O que a síntese diz
- O que a fonte oficial diz
- Impacto: ALTO / MÉDIO / BAIXO
- Recomendação de correção

### SEÇÃO 3 — LACUNAS (o que fontes oficiais trazem e NÃO estava na síntese)
Para cada informação nova e relevante:
- **L-01 — [Título]**
- Conteúdo completo
- Fonte
- Importância: CRÍTICA / IMPORTANTE / COMPLEMENTAR

### SEÇÃO 4 — ALERTAS (controvérsias ativas, liminares, mudanças pendentes)
Para cada controvérsia:
- **A-01 — [Título]**
- Tema em disputa
- Posições divergentes
- Status atual
- Risco: ALTO / MÉDIO / BAIXO

## Ferramentas
- Usar `search_web` (Antigravity) ou `WebSearch` (Claude Code) para legislação atualizada, jurisprudência, normativos
- Verificar datas de vigência e alterações legislativas posteriores ao curso
- Se o curso é de direito/tributos: verificar STF, STJ, portarias, INs publicadas após a data do curso

## Salvar em
`{PATH_OUTPUT}/VALIDACAO_E_DELTA.md`
