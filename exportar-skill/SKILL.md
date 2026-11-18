---
name: exportar-skill
description: >
  Leva as skills pessoais desta máquina (Claude Code, Antigravity e OpenClaude; Codex sob pedido)
  para a pasta Master da rede, de onde o instalar-skills.bat e o sync-skills.ps1 as distribuem.
  Compara origem x Master, mostra só o que mudou e confirma antes de copiar. ACIONAR quando o
  usuário digitar /exportar-skill ou disser: exportar minhas skills, exportar skill, atualizar a
  pasta da rede, mandar as skills pra rede, subir as skills pro Master, o que mudou nas skills,
  quais skills estão desatualizadas na rede, backup das minhas skills, sincronizar minhas skills.
---

# exportar-skill — das pastas locais para o Master da rede

Caminho inverso da instalação: pega as skills desta máquina e as leva ao Master
(`\\truenas.local\Tools\Skills do Claude`, com fallback `T:\Skills do Claude`). Do Master, o
`instalar-skills.bat` e o `sync-skills.ps1` distribuem para as outras máquinas e plataformas.

## Origens

| Plataforma | Pasta | Entra na origem automática? |
|---|---|---|
| Claude Code | `%USERPROFILE%\.claude\skills` | Sim |
| Antigravity | `%USERPROFILE%\.gemini\config\skills` | Sim |
| OpenClaude | `%USERPROFILE%\.openclaude\skills` | Sim, se a pasta existir |
| Codex | `%USERPROFILE%\.agents\skills` | Não: só com `-Source` |

Se a mesma skill existir em mais de uma origem automática com conteúdo diferente, prevalece a
modificada mais recentemente. Depois de exportar, o script alinha as outras origens automáticas
desta máquina com a versão exportada.

O Codex fica fora de propósito: ele guarda versões adaptadas das skills, e tratá-las como origem
sobrescreveria o Master com a adaptação. Para subir uma skill criada no Codex, o usuário precisa
pedir isso; use `-Source "$env:USERPROFILE\.agents\skills" -Skills <nome>`.

Skills de plugins e marketplaces não entram: só as pessoais das pastas acima.

## Fluxo: comparar, mostrar, confirmar, exportar

O script é `scripts/export-skills.ps1`, na pasta desta skill. Chame com o operador `&` na própria
sessão do PowerShell, nunca com `powershell -File`: com `-File`, `-Skills a,b,c` chega como um
nome só. Comando base (localiza o script em qualquer plataforma):

```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force -ErrorAction SilentlyContinue; $s = '.claude','.gemini\config','.openclaude','.agents' | % { "$env:USERPROFILE\$_\skills\exportar-skill\scripts\export-skills.ps1" } | ? { Test-Path $_ } | select -First 1; & $s -Diff
```

Nos passos seguintes, troque só o final (`-Diff`) pelos parâmetros indicados.

1. **Comparar** com `-Diff`. Devolve JSON com `novas`, `atualizadas`, `iguais`, `soNoDestino` e a
   lista `skills` (`name`, `status` NOVA | ATUALIZADA | IGUAL, `files`, `sizeKB`, `modified`). A
   comparação é por conteúdo (sha256 por arquivo), não por data nem tamanho.
2. **Mostrar** uma tabela curta só com NOVAS e ATUALIZADAS; das IGUAIS, diga só a quantidade. Se
   houver `soNoDestino` (skills que só existem no Master, vindas de outra máquina), apenas informe:
   o script nunca as apaga.
3. **Confirmar** quais vão. Com a ferramenta nativa de perguntas da plataforma, use seleção
   múltipla; sem ela, ou com muitas pendentes, liste numerado e aceite número ou nome. Ofereça
   sempre "todas as pendentes". Se o usuário já disse quais (`/exportar-skill todas`,
   `/exportar-skill checklist-ma-fiscal e processar-ncm-fiscal`), não pergunte de novo. Se não houver
   pendentes, diga que o Master está em dia e pare.
4. **Exportar** só as confirmadas, avisando antes em uma linha quantas skills, para qual pasta e
   que o modo é espelho (apaga arquivos obsoletos dentro da pasta de cada skill no destino):
   - pendentes (caso comum): `-Skills pendentes`
   - selecionadas, por vírgula e sem espaço: `-Skills checklist-ma-fiscal,processar-ncm-fiscal`
   - todas, inclusive as iguais (só se pedirem recópia completa): `-Skills all`
5. **Resumir**: para cada skill, NOVA ou ATUAL e se deu OK, mais a linha final do script. Lembre
   que as outras máquinas e plataformas recebem a mudança rodando o `instalar-skills.bat` ou o
   `sync-skills.ps1` do Master.

## Parâmetros do script

- `-Diff`: compara e devolve o JSON. Não copia nada.
- `-List`: lista as skills da origem em JSON e sai.
- `-Skills`: omitido ou `pendentes` = NOVAS + ATUALIZADAS; `all` = todas; `a,b,c` = só essas.
- `-Source "<caminho>"`: força uma origem única (desliga a consolidação e o alinhamento local).
- `-Destination "<caminho>"`: troca o destino. Use só se o usuário pedir outra pasta.
- `-Additive`: atualiza sem apagar (`/E` no lugar de `/MIR`). Use só se o usuário pedir.

Pastas `__pycache__` são ignoradas na comparação e na cópia.

## Erros comuns

| Mensagem | Causa | Reação |
|---|---|---|
| `nenhuma pasta de origem encontrada` | Nenhuma das origens automáticas existe nesta máquina. | Confirme que há skills instaladas. |
| `Nenhuma skill (...) encontrada na origem` | Pasta sem subpasta com `SKILL.md`. | Informe que não há o que exportar. |
| `Nada a exportar: o destino ja esta em dia.` | Nenhuma pendente. | Normal. |
| `[AVISO] skill nao encontrada na origem, ignorada: X` | Nome digitado não existe. | Mostre os nomes válidos do `-Diff`. |
| `origem e destino sao a mesma pasta` | `-Destination` aponta para a origem. | Aponte para o Master. |
| `ERRO (robocopy codigo >=8)` | Falha de cópia; código 16 em caminho UNC costuma ser rede fora ou sem permissão. | Cite o código; confira se `\\truenas.local` responde e se há arquivo aberto. |

## Não faça

- Não copie sem comparar e confirmar: esse é o propósito da skill.
- Não apague skills que só existem no destino.
- Não espelhe com `/MIR` na raiz do Master: apagaria `backup\`, `instalar-skills.bat` e
  `sync-skills.ps1`. O script espelha por subpasta de skill; não o reescreva.
- Não use `.Path` do `Resolve-Path` em caminho de rede: em UNC o robocopy devolve erro 16. O
  script usa `.ProviderPath`.
