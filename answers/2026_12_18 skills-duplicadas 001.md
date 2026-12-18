# Decisões — skills-duplicadas — 2026-12-18

**Contexto:** skills apareciam duplicadas ou triplicadas no OpenClaude. Causas: plugin do Matt somado à cópia solta, nomes antigos sem `-fiscal` nunca aposentados e `SKILL.md` internos da `planejar-v9` lidos como skills.
**Modo:** levantar

| # | Peso | Pergunta | Decisão | Consequência |
|---|---|---|---|---|
| 1 | Importante | Plugin do Matt e cópia solta no OpenClaude | Manter o plugin e parar a cópia | `atualizar-matt-skills.ps1` apaga as cópias quando o plugin está ativo no `settings.json`; nomes ficam com o prefixo `mattpocock-skills:` |
| 2 | Importante | `SKILL.md` internos da `planejar-v9` | Remover a `planejar-v9` | Pasta removida da Master e listada em `skills-removidas.txt` |
| 3 | Importante | 12 nomes antigos sem `-fiscal` | Listar em `skills-removidas.txt` e rodar o sync | Pastas apagadas em todos os destinos |
| 4 | Importante | O que fazer com as mudanças | Um commit e push | Publicado no GitHub; os outros PCs recebem no próximo sync |
| 5 | Detalhe | Registrar que o OpenClaude lê `SKILL.md` em subpastas | Registrar | Linha nova em `~/.openclaude/rules/openclaude-instalacao.md` |

**Confirmações:** nenhuma
**Premissas:** nenhuma
**Ainda em aberto:** nenhuma
