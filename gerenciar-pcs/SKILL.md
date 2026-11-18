---
name: gerenciar-pcs
description: Frota de PCs por SSH (beatriz, diego, fabio) — inventaria, sincroniza skills com a Master, atualiza context-mode/caveman e apps de IA, e roda qualquer comando ou script em um host, alguns ou todos em paralelo. ACIONAR quando o usuário disser: atualizar os PCs, sincronizar as máquinas, atualizar as skills deles, instalar X na máquina do diego, rodar isso em todas as máquinas, como estão as máquinas, checar versão nos outros PCs, mudar uma config no PC da beatriz.
---

# gerenciar-pcs

Esta máquina administra a **frota** por SSH com chave. O driver é `scripts\frota.ps1`; os scripts de
sincronização ficam na mesma pasta. A frota padrão é `scripts\hosts.txt`
(aliases de `~/.ssh/config`); `-Hosts a,b` restringe.

Toda tarefa segue o mesmo ciclo: **inventário → alteração → inventário**. Termina quando o segundo
inventário mostra o estado pedido em cada host alvo e o Resumo traz `OK` em todos; host com `FALHA`
é reportado com a saída dele.

```powershell
$frota = "$HOME\.claude\skills\gerenciar-pcs\scripts\frota.ps1"
powershell -NoProfile -ExecutionPolicy Bypass -File $frota status
```

`status` mostra por host: usuário, versões de node/git/claude/openclaude/codex/agy, plugins do Claude
Code e contagem de skills por app. Não altera nada.

## Rodar algo avulso

Comando curto, com aspas simples:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File $frota run -Hosts diego,fabio -Command 'node --version'
```

Qualquer coisa com aspas duplas, várias linhas ou lógica vai num `.ps1` no scratchpad e sobe por `script`
(copia, executa, apaga a cópia remota; o exit code do script vira o resultado do host):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File $frota script -Hosts beatriz -Path C:\caminho\ajuste.ps1 -ScriptArgs '-Falhar'
```

Escreva o script **idempotente** e, quando ele edita um arquivo de configuração, com backup ao lado
(`*.bak-frota`) na primeira execução. Para diferenças por máquina, um script por host ou um `switch ($env:COMPUTERNAME)`.

## Sincronizar skills com a Master

A Master é `\\truenas.local\Tools\Skills do Claude`. Os hosts não a enxergam pela sessão SSH, então o
script a copia para `~/skills-master` em cada um e roda o `sync-skills.ps1` de lá.

```powershell
cd $HOME\.claude\skills\gerenciar-pcs\scripts
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy-skills.ps1 -Hosts beatriz,diego,fabio
```

Sem `-Apply` só compara: por app, `novas / diferentes / iguais / so-locais`. Mostre o resultado ao
usuário e aplique depois do sim dele:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy-skills.ps1 -Hosts beatriz,diego,fabio -Apply -KeepNewerOn diego
```

`-KeepNewerOn diego` é regra do usuário: o diego edita skills na máquina dele, e a skill local com arquivo
mais novo que o da Master fica como está. Depois de aplicar, rode a comparação de novo: `diferentes` no
diego são as preservadas; nos demais deve ser 0.

## Atualizar context-mode, caveman e apps

```powershell
cd $HOME\.claude\skills\gerenciar-pcs\scripts
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy-remote.ps1 -Hosts beatriz,diego,fabio -SetupArgs '-Update,-SkipDoctor'
```

Instala o que falta e atualiza o que existe em Claude Code, OpenClaude, Codex e Antigravity. Detalhes e
motivos em `C:\Users\USER\Desktop\GIT\otimizar-agentes\claude_code_setup.md`. Um app novo entra como seção do `setup-stack.ps1`
quando deve existir em toda a frota; instalação pontual vai por `script`.

## Pegadinhas

- **Aspas duplas em `-Command`** quebram o argv do `powershell -File` (`Não é possível localizar um parâmetro posicional`). Use aspas simples ou `script`.
- **`claude` fora do PATH no fabio**: ele usa o binário embutido do VS Code e do app. `fora do PATH` no `status` é normal ali; os plugins listados logo abaixo provam a instalação.
- **Sem elevação**: SSH não abre UAC. O que exige administrador (winget de sistema, serviços, HKLM) fica para a pessoa na máquina; diga isso em vez de tentar contornar.
- **Sem janela**: a sessão SSH não tem desktop. Instalador que abre GUI trava até o `-TimeoutSec` (900 s); use o modo silencioso do instalador.
- **Hooks e plugins carregam ao abrir sessão**: depois de atualizar, a pessoa reabre o app para valer.
- **Login expirado** (ex.: OAuth do Claude Code no diego) só a pessoa resolve; a instalação segue válida.
- **PII e segredos**: tokens e senhas ficam fora de `-Command` e dos scripts enviados.
- **Host novo**: alias com chave em `~/.ssh/config`, uma linha em `scripts\hosts.txt`, e o usuário SSH é a conta Windows que usa os apps (plugins e skills são por usuário).
