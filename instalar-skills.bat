@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title Skills Claude + Antigravity + Codex + OpenClaude - Instalador / Atualizador
:: ------------------------------------------------------------------------------
:: instalar-skills.bat - menu de instalacao, sincronizacao e exportacao das skills
::
:: Roda de onde estiver: do Master (T:\Skills do Claude) ou da copia espelhada no
:: CLI. Quando a pasta JA E o CLI/Antigravity, as opcoes 1-5 nao se aplicam e so a 6 funciona.
::
:: Este arquivo e salvo em UTF-8 SEM BOM, com CRLF. A moldura usa caracteres de
:: caixa e e o "chcp 65001" acima que os faz aparecer. Nao converta para ANSI nem
:: acrescente BOM: o BOM corrompe a primeira linha e o ANSI quebra a moldura.
::
::   1-4  copiam skill por skill para TODOS os destinos ativos:
::          Claude CLI   %USERPROFILE%\.claude\skills          (sempre)
::          Antigravity  %USERPROFILE%\.gemini\config\skills   (sempre)
::          Codex        %USERPROFILE%\.agents\skills          (so se existir %USERPROFILE%\.codex)
::          OpenClaude   %USERPROFILE%\.openclaude\skills      (so se existir %USERPROFILE%\.openclaude)
::        No Codex, skill que ja existe la so e sobrescrita quando o Master traz
::        agents\openai.yaml (marca de skill multiplataforma); as demais sao preservadas.
::   5    chama o sync-skills.ps1 da suite (Master -> todos os destinos + Desktop)
::   6    gera backup\<AAAA_MM_DD> - Backup de <N> Skills.zip e nao altera nada.
::        O codigo PowerShell do zip vive no fim deste arquivo, entre os marcadores
::        PS_EXPORT, e e lido pelo proprio bat na hora de rodar - nao ha script extra.
::
:: NOCOLOR=1 no ambiente desliga as cores; a moldura permanece.
:: ------------------------------------------------------------------------------

set "ORIGEM=%~dp0"
set "DESTINO=%USERPROFILE%\.claude\skills"
set "DESTINO_AGY=%USERPROFILE%\.gemini\config\skills"
:: Destinos: D_<sigla> = pasta de skills, L_<sigla> = rotulo longo, K_<sigla> = rotulo curto.
:: DESTS lista as siglas ativas nesta maquina; todo laco de copia/conferencia percorre DESTS.
set "D_CLI=%DESTINO%"
set "D_AGY=%DESTINO_AGY%"
set "D_CDX=%USERPROFILE%\.agents\skills"
set "D_OCL=%USERPROFILE%\.openclaude\skills"
set "L_CLI=Claude CLI" & set "L_AGY=Antigravity" & set "L_CDX=Codex" & set "L_OCL=OpenClaude"
set "K_CLI=Claude" & set "K_AGY=AGY" & set "K_CDX=Codex" & set "K_OCL=OpenClaude"
set "DESTS=CLI AGY"
set /a NDEST=2
if exist "%USERPROFILE%\.codex\" (set "DESTS=!DESTS! CDX" & set /a NDEST+=1)
if exist "%USERPROFILE%\.openclaude\" (set "DESTS=!DESTS! OCL" & set /a NDEST+=1)
for %%T in (%DESTS%) do if not exist "!D_%%T!" mkdir "!D_%%T!"

:: ---- a origem precisa estar alcancavel ---------------------------------------
:: %~dp0 ja aponta para a pasta deste .bat, inclusive em UNC (\\servidor\share\),
:: entao o instalador roda direto da rede em qualquer maquina, sem mapear unidade
:: nem editar caminho. So que, se a rede estiver fora do ar, o "for /d" abaixo nao
:: falha: ele apenas nao acha nada e a tela mostraria 0 skills, como se o Master
:: estivesse vazio. O teste abaixo transforma esse silencio num aviso claro.
if exist "%ORIGEM%." goto :origem_ok
echo.
echo   Nao consegui ler a pasta de origem:
echo     %ORIGEM%
echo.
echo   Se o caminho acima comeca com \\, a rede esta fora do ar, sem permissao, ou
echo   voce ainda nao autenticou no servidor. Abra a pasta no Explorer uma vez e
echo   rode de novo. Se preferir, copie a pasta inteira para o disco local e rode
echo   o instalador de la: ele usa sempre a pasta onde esta.
echo.
pause
exit /b 1
:origem_ok
set "MESMA="
for %%T in (%DESTS%) do if /i "%ORIGEM%"=="!D_%%T!\" set "MESMA=1"
set "ORIGEM_X=%ORIGEM:~0,-1%"

:: ---- cores (ANSI; Windows 10+ e sem NOCOLOR) ---------------------------------
set "C_RESET=" & set "C_TIT=" & set "C_KEY=" & set "C_HI=" & set "C_DIM=" & set "C_TXT=" & set "C_OK=" & set "C_ERR=" & set "C_PR="
set "COR=0"
if defined NOCOLOR goto :sem_cor
for /f "tokens=4 delims=[] " %%v in ('ver') do set "WINVER=%%v"
for /f "tokens=1 delims=." %%m in ("%WINVER%") do set "WINMAJ=%%m"
if not defined WINMAJ goto :sem_cor
if %WINMAJ% LSS 10 goto :sem_cor
for /f %%a in ('echo prompt $E ^| cmd') do set "ESC=%%a"
if not defined ESC goto :sem_cor
set "COR=1"
set "C_RESET=%ESC%[0m"
set "C_TIT=%ESC%[1;96m"
set "C_KEY=%ESC%[93m"
set "C_HI=%ESC%[93m"
set "C_DIM=%ESC%[90m"
set "C_TXT=%ESC%[97m"
set "C_OK=%ESC%[92m"
set "C_ERR=%ESC%[91m"
set "C_PR=%ESC%[96m"
:sem_cor

:: ---- moldura: 82 colunas (borda + 80 + borda); duas celulas = 41 + 38 --------
set "SPACES=                                                                                                                        "
set "DASHES=────────────────────────────────────────────────────────────────────────────────"
set "DOTS=................................................................................"
set "V=%C_DIM%│%C_RESET%"

:: ==============================================================================
:menu
cls
call :scan
call :topo "SKILLS - %NDEST% DESTINOS" "instalar-skills.bat"
call :row_vazia
set "p=  Master       %ORIGEM_X%"
set "c=  %C_DIM%Master       %C_RESET%%C_TXT%%ORIGEM_X%%C_RESET%"
if defined MESMA set "p=  Pasta        %ORIGEM_X%"
if defined MESMA set "c=  %C_DIM%Pasta        %C_RESET%%C_TXT%%ORIGEM_X%%C_RESET%"
call :row p c
for %%T in (%DESTS%) do (
  set "lb=!L_%%T!!SPACES!"
  set "lb=!lb:~0,13!"
  set "p=  !lb!!D_%%T!"
  set "c=  %C_DIM%!lb!%C_RESET%%C_TXT%!D_%%T!%C_RESET%"
  call :row p c
)
call :row_vazia
if defined MESMA goto :menu_mesma
set "p=  %N% nesta pasta    %INST% em todos    %NOVA% pendentes    %EXTRA% so locais"
set "c=  %C_TXT%%N%%C_RESET%%C_DIM% nesta pasta    %C_RESET%%C_TXT%%INST%%C_RESET%%C_DIM% em todos    %C_RESET%!C_NOVA!%NOVA%%C_RESET%%C_DIM% pendentes    %C_RESET%%C_TXT%%EXTRA%%C_RESET%%C_DIM% so locais%C_RESET%"
call :row p c
goto :menu_grade
:menu_mesma
set "p=  Esta pasta JA E destino: 1 a 5 nao se aplicam. A 6 exporta as %N% skills daqui."
set "c=  %C_HI%Esta pasta JA E destino:%C_RESET%%C_DIM% 1 a 5 nao se aplicam. A 6 exporta as %N% skills daqui.%C_RESET%"
call :row p c
:menu_grade
call :split
call :grp L 41 "INSTALAR (%NDEST% DESTINOS)"
call :grp R 38 "SINCRONIZAR"
call :row2
call :cel L 41 "[1]" "Diagnostico" "" C_DIM "%NDEST% destinos"
call :cel R 38 "[5]" "Sync oficial" "recomendado" C_OK ""
call :row2
call :cel L 41 "[2]" "Instalar uma" "" C_DIM "da lista"
call :sub R 38 "Master -> todos os destinos"
call :row2
call :cel L 41 "[3]" "Instalar pendentes" "%NOVA%" C_NOVA " skills"
call :vazia R 38
call :row2
call :cel L 41 "[4]" "Atualizar existentes" "%INST%" C_TXT " skills"
call :grp R 38 "EXPORTAR"
call :row2
call :vazia L 41
call :cel R 38 "[6]" "Exportar para zip" "" C_DIM "backup\"
call :row2
set "p=  [0]  Sair"
set "c=  %C_DIM%[0]  Sair%C_RESET%"
call :pad L p c 41
call :sub R 38 "todas ou so algumas"
call :row2
call :fundo2
echo %C_DIM%  2-4 instalam em todos os destinos.  5 roda sync-skills.ps1.  6 gera zip.%C_RESET%
echo.
set "OPC="
set /p "OPC=  %C_PR%Escolha > %C_RESET%"
:: Entrada vazia repetida = stdin esgotado (uso por pipe): sai em vez de redesenhar para sempre.
if not defined OPC (set /a VAZIO+=1) else (set /a VAZIO=0)
if !VAZIO! geq 5 goto :fim
if "!OPC!"=="1" goto :do_listar
if "!OPC!"=="2" goto :do_especifica
if "!OPC!"=="3" goto :do_novas
if "!OPC!"=="4" goto :do_atualizar
if "!OPC!"=="5" goto :do_sync
if "!OPC!"=="6" goto :do_exportar
if "!OPC!"=="0" goto :fim
goto :menu

:: ==============================================================================
:: Inventario: NAME[1..N] da pasta de origem; INST/NOVA contra Claude + Antigravity; EXTRA = so no CLI
:scan
set /a N=0, INST=0, NOVA=0, EXTRA=0
for /d %%D in ("%ORIGEM%*") do (
  if exist "%%D\SKILL.md" (
    set /a N+=1
    set "NAME[!N!]=%%~nxD"
    set "ok_both=1"
    for %%T in (%DESTS%) do if not exist "!D_%%T!\%%~nxD\SKILL.md" set "ok_both=0"
    if "!ok_both!"=="1" (set /a INST+=1) else (set /a NOVA+=1)
  )
)
for /d %%D in ("%DESTINO%\*") do if exist "%%D\SKILL.md" if not exist "%ORIGEM%%%~nxD\SKILL.md" set /a EXTRA+=1
set "C_NOVA=%C_TXT%"
if %NOVA% gtr 0 set "C_NOVA=%C_HI%"
exit /b

:: ==============================================================================
:do_listar
cls
call :topo "DIAGNOSTICO" "Master x %NDEST% destinos"
call :row_vazia
set "nm=skill!SPACES!"
set "nm=!nm:~0,34!"
set "p=    #   !nm!estado"
set "c=%C_DIM%!p!%C_RESET%"
call :row p c
for /l %%i in (1,1,%N%) do (
  set "num=   %%i"
  set "num=!num:~-3!"
  set "nm=!NAME[%%i]!!SPACES!"
  set "nm=!nm:~0,34!"
  set "falta=" & set "tem=0"
  for %%T in (%DESTS%) do (
    if exist "!D_%%T!\!NAME[%%i]!\SKILL.md" (set "tem=1") else (set "falta=!falta! !K_%%T!")
  )
  if not defined falta (
    set "p=  !num!   !nm!instalada (todos)"
    set "c=  %C_DIM%!num!%C_RESET%   %C_TXT%!nm!%C_RESET%%C_DIM%instalada (todos)%C_RESET%"
  ) else if "!tem!"=="1" (
    set "p=  !num!   !nm!falta:!falta!"
    set "c=  %C_DIM%!num!%C_RESET%   %C_HI%!nm!falta:!falta!%C_RESET%"
  ) else (
    set "p=  !num!   !nm!NOVA"
    set "c=  %C_DIM%!num!%C_RESET%   %C_HI%!nm!NOVA%C_RESET%"
  )
  call :row p c
)
call :row_vazia
set "p=  %N% aqui    %NOVA% pendentes    %INST% instaladas em todos"
set "c=  %C_TXT%%N%%C_RESET%%C_DIM% aqui    %C_RESET%!C_NOVA!%NOVA%%C_RESET%%C_DIM% pendentes    %C_RESET%%C_TXT%%INST%%C_RESET%%C_DIM% instaladas em todos%C_RESET%"
call :row p c
call :row_vazia
set "p=  SO NO CLI   existem so na sua maquina; este instalador nunca as apaga"
set "c=  %C_TIT%SO NO CLI%C_RESET%%C_DIM%   existem so na sua maquina; este instalador nunca as apaga%C_RESET%"
call :row p c
set /a cExtra=0
for /d %%D in ("%DESTINO%\*") do if exist "%%D\SKILL.md" if not exist "%ORIGEM%%%~nxD\SKILL.md" (
  set /a cExtra+=1
  set "p=  -  %%~nxD"
  set "c=  %C_DIM%-  %C_RESET%%C_TXT%%%~nxD%C_RESET%"
  call :row p c
)
if %cExtra% gtr 0 goto :listar_fim
set "p=  -  nenhuma"
set "c=  %C_DIM%-  nenhuma%C_RESET%"
call :row p c
:listar_fim
call :fundo
echo.
echo %C_DIM%  Enter volta ao menu%C_RESET%
call :espera
goto :menu

:: ==============================================================================
:do_especifica
if defined MESMA goto :menu
cls
call :topo "INSTALAR UMA" "da lista"
call :row_vazia
set "p=  Numero ou nome da skill. Vazio volta ao menu.   * = ainda nao instalada"
set "c=%C_DIM%!p!%C_RESET%"
call :row p c
call :split
call :lista2col
call :fundo2
set "sel="
set /p "sel=  %C_PR%Escolha > %C_RESET%"
if not defined sel goto :menu
set "sel=!sel:"=!"
for /f "tokens=1 delims=*? " %%a in ("!sel!") do set "sel=%%a"
if not defined sel goto :menu
set "alvo="
for /l %%i in (1,1,%N%) do if "%%i"=="!sel!" set "alvo=!NAME[%%i]!"
if not defined alvo if exist "%ORIGEM%!sel!\SKILL.md" set "alvo=!sel!"
if not defined alvo (
  echo   %C_HI%Nao achei "!sel!" na lista.%C_RESET%
  timeout /t 2 >nul
  goto :do_especifica
)
set /a OKC=0, ERRC=0
cls
call :topo "INSTALAR UMA" "1 de %N%"
call :row_vazia
call :apply "!alvo!"
call :row_vazia
call :resultado "" 0
goto :menu

:: ==============================================================================
:do_novas
if defined MESMA goto :menu
cls
call :topo "INSTALAR PENDENTES" "%NOVA% de %N%"
call :row_vazia
set /a OKC=0, ERRC=0, SKIP=0
for /l %%i in (1,1,%N%) do (
  set "ok_both=1"
  for %%T in (%DESTS%) do if not exist "!D_%%T!\!NAME[%%i]!\SKILL.md" set "ok_both=0"
  if "!ok_both!"=="1" (set /a SKIP+=1) else (call :apply "!NAME[%%i]!")
)
if %NOVA% gtr 0 goto :novas_fim
set "p=  Nenhuma skill pendente: tudo que esta aqui ja esta em todos os destinos."
set "c=%C_DIM%!p!%C_RESET%"
call :row p c
:novas_fim
call :row_vazia
call :resultado "ja existiam em todos" %SKIP%
goto :menu

:: ==============================================================================
:do_atualizar
if defined MESMA goto :menu
cls
call :topo "ATUALIZAR EXISTENTES" "%INST% de %N%"
call :row_vazia
set /a OKC=0, ERRC=0, SKIP=0
for /l %%i in (1,1,%N%) do (
  set "has_any=0"
  for %%T in (%DESTS%) do if exist "!D_%%T!\!NAME[%%i]!\SKILL.md" set "has_any=1"
  if "!has_any!"=="1" (call :apply "!NAME[%%i]!") else (set /a SKIP+=1)
)
if %INST% gtr 0 goto :atualizar_fim
set "p=  Nenhuma skill instalada ainda: use a opcao 3 para instalar as novas."
set "c=%C_DIM%!p!%C_RESET%"
call :row p c
:atualizar_fim
call :row_vazia
call :resultado "novas, nao tocadas" %SKIP%
goto :menu

:: ==============================================================================
:do_sync
cls
call :topo "SYNC OFICIAL" "sync-skills.ps1"
call :row_vazia
if exist "%ORIGEM%sync-skills.ps1" goto :sync_roda
set "p=  sync-skills.ps1 nao esta nesta pasta."
set "c=  %C_HI%sync-skills.ps1 nao esta nesta pasta.%C_RESET%"
call :row p c
set "p=  Ele mora na pasta Master da suite. Rode o instalador de la para sincronizar."
set "c=%C_DIM%!p!%C_RESET%"
call :row p c
call :row_vazia
call :fundo
echo.
echo %C_DIM%  Enter volta ao menu%C_RESET%
call :espera
goto :menu
:sync_roda
set "p=  Master -> Claude, Antigravity, Codex, OpenClaude e Desktop pelo script oficial."
set "c=%C_DIM%!p!%C_RESET%"
call :row p c
call :row_vazia
call :fundo
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%ORIGEM%sync-skills.ps1"
set "rc=!errorlevel!"
echo.
if !rc!==0 (
  echo   %C_OK%Sync concluido%C_RESET%%C_DIM%  sem pendencias.%C_RESET%
) else (
  echo   %C_HI%Sync terminou com codigo !rc!%C_RESET%%C_DIM%  veja as linhas AVISO / FALHA acima.%C_RESET%
)
echo.
echo %C_DIM%  Enter volta ao menu%C_RESET%
call :espera
goto :menu

:: ==============================================================================
:do_exportar
if %N% lss 1 goto :menu
cls
call :topo "EXPORTAR PARA ZIP" "grava em backup\"
call :row_vazia
set "p=  Numeros com virgula, T = todas, 0 = voltar.   * = ainda nao instalada"
set "c=%C_DIM%!p!%C_RESET%"
call :row p c
call :split
call :lista2col
call :fundo2
:exp_pergunta
set "sel="
set /p "sel=  %C_PR%Escolha > %C_RESET%"
if not defined sel goto :menu
if "!sel!"=="0" goto :menu
set "sel=!sel:"=!"
for /l %%i in (1,1,%N%) do set "SEL[%%i]="
set /a Q=0, BAD=0
set "BADS="
if /i not "!sel!"=="T" goto :exp_tokens
for /l %%i in (1,1,%N%) do set "SEL[%%i]=1"
set /a Q=%N%
goto :exp_selecionado
:exp_tokens
if not defined sel goto :exp_tokens_fim
set "resto="
for /f "tokens=1* delims=, " %%a in ("!sel!") do (
  call :marcar "%%a"
  set "resto=%%b"
)
set "sel=!resto!"
goto :exp_tokens
:exp_tokens_fim
if !BAD! gtr 0 (
  echo   %C_HI%Nao entendi:!BADS!%C_RESET%   %C_DIM%use numeros da lista, T ou 0.%C_RESET%
  goto :exp_pergunta
)
if !Q!==0 goto :exp_pergunta
:exp_selecionado
set "BKP=%ORIGEM%backup"
if not exist "!BKP!" mkdir "!BKP!"
set "HOJE="
for /f "delims=" %%d in ('powershell -NoProfile -Command "Get-Date -Format yyyy_MM_dd"') do set "HOJE=%%d"
if not defined HOJE (
  echo   %C_ERR%Nao consegui obter a data pelo PowerShell.%C_RESET%
  timeout /t 3 >nul
  goto :menu
)
set "ZIPN=!HOJE! - Backup de !Q! Skills"
set "ZIP=!BKP!\!ZIPN!.zip"
set /a seq=1
:exp_nome
if not exist "!ZIP!" goto :exp_nome_ok
set /a seq+=1
set "ZIP=!BKP!\!ZIPN! (!seq!).zip"
goto :exp_nome
:exp_nome_ok
set "LISTA=%TEMP%\skills_export_%RANDOM%.txt"
(for /l %%i in (1,1,%N%) do if defined SEL[%%i] echo !NAME[%%i]!) > "%LISTA%"
echo.
call :topo "EXPORTANDO" "!Q! de %N%"
set "EXP_BAT=%~f0"
set "EXP_ORIGEM=%ORIGEM%"
set "EXP_ZIP=!ZIP!"
set "EXP_LISTA=!LISTA!"
set "EXP_COR=%COR%"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t=[IO.File]::ReadAllText($env:EXP_BAT,[Text.Encoding]::UTF8); $m='::PS_EXPORT_'; $i=$t.IndexOf($m+'BEGIN'); $j=$t.IndexOf($m+'END'); $c=$t.Substring($i+17,$j-$i-17); try { Invoke-Expression $c; exit 0 } catch { exit 1 }"
set "rc=!errorlevel!"
del "%LISTA%" >nul 2>&1
call :fundo
echo.
if !rc! neq 0 (
  echo   %C_ERR%A exportacao falhou.%C_RESET%%C_DIM%  Nada ficou em backup\ e nenhuma skill foi alterada.%C_RESET%
) else (
  echo %C_DIM%  Dois backups no mesmo dia: o segundo recebe o sufixo 2.  Nenhuma skill foi alterada.%C_RESET%
)
echo.
echo %C_DIM%  Enter volta ao menu%C_RESET%
call :espera
goto :menu

:: Marca um token da selecao (numero da lista ou nome exato); conta os invalidos em BAD.
:marcar
set "mk_tok=%~1"
if not defined mk_tok exit /b
set "mk_hit="
for /l %%i in (1,1,%N%) do if "%%i"=="!mk_tok!" set "mk_hit=%%i"
if not defined mk_hit for /l %%i in (1,1,%N%) do if /i "!NAME[%%i]!"=="!mk_tok!" set "mk_hit=%%i"
if not defined mk_hit (
  set /a BAD+=1
  set "BADS=!BADS! !mk_tok!"
  exit /b
)
if not defined SEL[%mk_hit%] (
  set "SEL[%mk_hit%]=1"
  set /a Q+=1
)
exit /b

:: ==============================================================================
:: Copia uma skill para todos os destinos ativos e imprime "nome ...... OK | ERRO n".
:: Codex: skill que ja existe la so e sobrescrita quando o Master traz agents\openai.yaml;
:: sem a marca, a adaptacao feita no Codex fica como esta.
:apply
set "ap_nm=%~1"
set "ap_rc=0"
for %%T in (%DESTS%) do (
  set "ap_go=1"
  if "%%T"=="CDX" if exist "!D_%%T!\!ap_nm!\SKILL.md" if not exist "%ORIGEM%!ap_nm!\agents\openai.yaml" set "ap_go=0"
  if "!ap_go!"=="1" (
    robocopy "%ORIGEM%!ap_nm!" "!D_%%T!\!ap_nm!" /MIR /XD __pycache__ /NFL /NDL /NJH /NJS /NP /R:2 /W:2 >nul
    if !errorlevel! gtr !ap_rc! set "ap_rc=!errorlevel!"
  )
)
if /i "!ap_nm!"=="executar-projeto" (
  if exist "%USERPROFILE%\.openclaude\" if exist "%ORIGEM%executar-projeto\assets\agentes" (
    if not exist "%USERPROFILE%\.openclaude\agents" mkdir "%USERPROFILE%\.openclaude\agents"
    copy /y "%ORIGEM%executar-projeto\assets\agentes\*.agent.md" "%USERPROFILE%\.openclaude\agents\" >nul 2>&1
  )
  if exist "%USERPROFILE%\.codex\" if exist "%ORIGEM%executar-projeto\assets\agentes\codex" (
    if not exist "%USERPROFILE%\.codex\agents" mkdir "%USERPROFILE%\.codex\agents"
    copy /y "%ORIGEM%executar-projeto\assets\agentes\codex\*.agent.toml" "%USERPROFILE%\.codex\agents\" >nul 2>&1
  )
  if exist "%ORIGEM%executar-projeto\assets\agentes" (
    if not exist "%USERPROFILE%\.claude\agents" mkdir "%USERPROFILE%\.claude\agents"
    copy /y "%ORIGEM%executar-projeto\assets\agentes\*.agent.md" "%USERPROFILE%\.claude\agents\" >nul 2>&1
  )
  if exist "%ORIGEM%executar-projeto\assets\agentes\antigravity" (
    if not exist "%USERPROFILE%\.gemini\config\agents" mkdir "%USERPROFILE%\.gemini\config\agents"
    copy /y "%ORIGEM%executar-projeto\assets\agentes\antigravity\*.md" "%USERPROFILE%\.gemini\config\agents\" >nul 2>&1
  )
)
if !ap_rc! geq 8 (
  set "ap_st=ERRO !ap_rc!"
  set "ap_sc=%C_ERR%ERRO !ap_rc!%C_RESET%"
  set /a ERRC+=1
) else (
  set "ap_st=OK"
  set "ap_sc=%C_OK%OK%C_RESET%"
  set /a OKC+=1
)
call :strlen ap_ln ap_nm
call :strlen ap_ls ap_st
set /a "ap_k=80 - 2 - ap_ln - 1 - 1 - ap_ls - 2"
if !ap_k! lss 1 set "ap_k=1"
set "ap_dots=!DOTS:~0,%ap_k%!"
set "p=  !ap_nm! !ap_dots! !ap_st!  "
set "c=  %C_TXT%!ap_nm!%C_RESET% %C_DIM%!ap_dots!%C_RESET% !ap_sc!  "
call :row p c
exit /b

:: Fecha a tela de resultado: regua, totais, aviso de erro, fundo e pausa.
:: %1 rotulo dos pulados (vazio = nao mostrar), %2 quantidade pulada
:resultado
call :rule
set "rs_err=%C_DIM%"
if %ERRC% gtr 0 set "rs_err=%C_ERR%"
set "rs_p=  Concluido   %OKC% ok   %ERRC% erro"
set "rs_c=  %C_TXT%Concluido%C_RESET%   %C_OK%%OKC%%C_RESET%%C_DIM% ok%C_RESET%   !rs_err!%ERRC%%C_RESET%%C_DIM% erro%C_RESET%"
if not "%~1"=="" (
  set "rs_p=!rs_p!   %~2 %~1"
  set "rs_c=!rs_c!   %C_TXT%%~2%C_RESET%%C_DIM% %~1%C_RESET%"
)
call :row rs_p rs_c
if %ERRC% gtr 0 (
  call :row_vazia
  set "rs_p=  Erro  robocopy devolveu codigo 8+: confira se a origem esta montada e repita."
  set "rs_c=  %C_ERR%Erro%C_RESET%%C_DIM%  robocopy devolveu codigo 8+: confira se a origem esta montada e repita.%C_RESET%"
  call :row rs_p rs_c
)
call :fundo
echo.
echo %C_DIM%  Enter volta ao menu%C_RESET%
call :espera
exit /b

:: ==============================================================================
:: Lista numerada em duas colunas (1..metade | metade+1..N); * marca as nao instaladas.
:lista2col
set /a HALF=(N+1)/2
for /l %%i in (1,1,%HALF%) do (
  set /a j=%%i+HALF
  call :item_lista L 41 %%i
  call :item_lista R 38 !j!
  call :row2
)
exit /b

:: %1 saida, %2 largura, %3 indice (acima de N = celula vazia)
:item_lista
if %~3 gtr %N% goto :item_vazio
set "il_num=  %~3"
set "il_num=!il_num:~-2!"
set "il_nm=!NAME[%~3]!"
set "il_ok=1"
for %%T in (%DESTS%) do if not exist "!D_%%T!\!il_nm!\SKILL.md" set "il_ok=0"
if "!il_ok!"=="1" (
  set "il_p=  !il_num! !il_nm!"
  set "il_c=  %C_DIM%!il_num!%C_RESET% %C_TXT%!il_nm!%C_RESET%"
) else (
  set "il_p=  !il_num! !il_nm! *"
  set "il_c=  %C_DIM%!il_num!%C_RESET% %C_HI%!il_nm! *%C_RESET%"
)
call :pad %~1 il_p il_c %~2
exit /b
:item_vazio
call :vazia %~1 %~2
exit /b

:: ==============================================================================
:: Primitivas da moldura. Toda linha tem 82 colunas: borda + 80 + borda.
:: ------------------------------------------------------------------------------
:: Tamanho de uma string. %1 saida, %2 NOME da variavel medida.
:strlen
setlocal enabledelayedexpansion
set "s=!%~2!#"
set "len=0"
for %%P in (4096 2048 1024 512 256 128 64 32 16 8 4 2 1) do (
  if "!s:~%%P,1!" neq "" (
    set /a "len+=%%P"
    set "s=!s:~%%P!"
  )
)
endlocal & set "%~1=%len%"
exit /b

:: Preenche ate a largura. %1 saida, %2 NOME do texto visivel, %3 NOME do texto
:: colorido, %4 largura. O visivel mede; o colorido sai. Se nao couber, corta o visivel.
:pad
call :strlen pd_len %~2
set /a "pd_k=%~4 - pd_len"
if %pd_k% lss 0 goto :pad_corta
set "%~1=!%~3!!SPACES:~0,%pd_k%!"
exit /b
:pad_corta
set "%~1=!%~2:~0,%~4!"
exit /b

:: Celula de opcao: "  [n]  rotulo <gap> tagA tagB  ". %1 saida, %2 largura, %3 tecla,
:: %4 rotulo, %5 tag A, %6 NOME da cor da tag A, %7 tag B (sempre apagada).
:cel
set "cel_p=  %~3  %~4"
set "cel_c=  %C_KEY%%~3%C_RESET%  %C_TXT%%~4%C_RESET%"
set "cel_t=%~5%~7"
call :strlen cel_l1 cel_p
call :strlen cel_l2 cel_t
set /a "cel_g=%~2 - cel_l1 - cel_l2 - 2"
if %cel_g% lss 1 set "cel_g=1"
set "cel_p=!cel_p!!SPACES:~0,%cel_g%!!cel_t!  "
set "cel_c=!cel_c!!SPACES:~0,%cel_g%!!%~6!%~5%C_RESET%%C_DIM%%~7%C_RESET%  "
call :pad %~1 cel_p cel_c %~2
exit /b

:: Linha apagada alinhada ao rotulo. %1 saida, %2 largura, %3 texto.
:sub
set "sb_p=       %~3"
set "sb_c=       %C_DIM%%~3%C_RESET%"
call :pad %~1 sb_p sb_c %~2
exit /b

:: Cabecalho de grupo. %1 saida, %2 largura, %3 texto.
:grp
set "gp_p=  %~3"
set "gp_c=  %C_TIT%%~3%C_RESET%"
call :pad %~1 gp_p gp_c %~2
exit /b

:: Celula vazia. %1 saida, %2 largura.
:vazia
set "%~1=!SPACES:~0,%~2!"
exit /b

:: Linha inteira. %1 NOME do texto visivel, %2 NOME do texto colorido.
:row
call :pad rw %~1 %~2 80
echo !V!!rw!!V!
exit /b

:row2
echo !V!!L!!V!!R!!V!
exit /b

:row_vazia
echo !V!!SPACES:~0,80!!V!
exit /b

:: Borda superior com titulo a esquerda e etiqueta a direita. %1 titulo, %2 etiqueta.
:topo
set "t_a=%~1"
set "t_b=%~2"
call :strlen t_la t_a
call :strlen t_lb t_b
set /a "t_k=82 - 8 - t_la - t_lb"
if %t_k% lss 1 set "t_k=1"
echo %C_DIM%┌─ %C_TIT%!t_a!%C_DIM% !DASHES:~0,%t_k%! !t_b! ─┐%C_RESET%
exit /b

:rule
echo %C_DIM%├!DASHES:~0,80!┤%C_RESET%
exit /b

:split
echo %C_DIM%├!DASHES:~0,41!┬!DASHES:~0,38!┤%C_RESET%
exit /b

:fundo
echo %C_DIM%└!DASHES:~0,80!┘%C_RESET%
exit /b

:fundo2
echo %C_DIM%└!DASHES:~0,41!┴!DASHES:~0,38!┘%C_RESET%
exit /b

:: Espera o Enter. E set /p, nao pause: le a LINHA inteira, e por pipe consome
:: exatamente uma linha - "pause" leria um byte e desalinharia o resto da entrada.
:espera
set "dummy="
set /p "dummy="
exit /b

:: ==============================================================================
:fim
echo.
echo %C_DIM%  Ate mais.%C_RESET%
endlocal
exit /b 0

:: ==============================================================================
:: Daqui para baixo o cmd nunca chega: e o PowerShell da opcao 6, extraido deste
:: mesmo arquivo pelos marcadores. Recebe por ambiente EXP_ORIGEM, EXP_ZIP,
:: EXP_LISTA (um nome de skill por linha, UTF-8) e EXP_COR (1 = cores ANSI).
:: Grava o zip com entradas "skill/arquivo" (barras normais) via .NET, imprime
:: uma linha por skill dentro da moldura e, se algo falhar, apaga o zip parcial.
:: ==============================================================================
::PS_EXPORT_BEGIN
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression | Out-Null
Add-Type -AssemblyName System.IO.Compression.FileSystem | Out-Null
$E = [string][char]27
$cor = ($env:EXP_COR -eq '1')
function Cor([string]$n) { if ($cor) { return $E + '[' + $n + 'm' } else { return '' } }
$DIM = Cor '90'; $TXT = Cor '97'; $OK = Cor '92'; $ERR = Cor '91'; $R = Cor '0'
$V = $DIM + [string][char]0x2502 + $R
function Row([string]$plain, [string]$colored) {
    $k = 80 - $plain.Length
    if ($k -lt 0) { $colored = $plain.Substring(0, 80); $k = 0 }
    Write-Host ($V + $colored + (' ' * $k) + $V)
}
$ptbr = [Globalization.CultureInfo]::GetCultureInfo('pt-BR')
function Tam([long]$b) {
    if ($b -lt 1MB) { return [string]::Format($ptbr, '{0:N0} KB', [math]::Ceiling($b / 1KB)) }
    return [string]::Format($ptbr, '{0:N1} MB', $b / 1MB)
}
$src = $env:EXP_ORIGEM
$zip = $env:EXP_ZIP
$names = @(Get-Content -LiteralPath $env:EXP_LISTA -Encoding UTF8 | Where-Object { $_.Trim() -ne '' })
$plan = @(); $nf = 0; $nb = [long]0
foreach ($n in $names) {
    $fs = @(Get-ChildItem -LiteralPath (Join-Path $src $n) -Recurse -File -Force)
    $plan += , @($n, $fs)
    $nf += $fs.Count
    foreach ($f in $fs) { $nb += $f.Length }
}
$sk = 'skills'; if ($names.Count -eq 1) { $sk = 'skill' }
Row '' ''
Row "  $($names.Count) $sk   $nf arquivos   $(Tam $nb)" ("  ${TXT}$($names.Count) $sk${R}${DIM}   $nf arquivos   $(Tam $nb)${R}")
Row '' ''
try {
    $st = New-Object IO.FileStream($zip, [IO.FileMode]::CreateNew)
    $ar = New-Object IO.Compression.ZipArchive($st, [IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($it in $plan) {
            $n = $it[0]
            foreach ($f in $it[1]) {
                $rel = $f.FullName.Substring($src.Length).TrimStart('\').Replace('\', '/')
                [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($ar, $f.FullName, $rel, [IO.Compression.CompressionLevel]::Optimal) | Out-Null
            }
            $lead = '.' * [math]::Max(1, 72 - $n.Length)
            Row "  $n $lead OK  " ("  ${TXT}$n${R} ${DIM}$lead${R} ${OK}OK${R}  ")
        }
    } finally {
        $ar.Dispose(); $st.Dispose()
    }
    $z = Get-Item -LiteralPath $zip
    $rel = 'backup\' + $z.Name
    Row '' ''
    Row "  Gravado  $rel   $(Tam $z.Length)" ("  ${OK}Gravado${R}  ${TXT}$rel${R}${DIM}   $(Tam $z.Length)${R}")
} catch {
    if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force -ErrorAction SilentlyContinue }
    $msg = $_.Exception.Message
    Row "  ERRO  $msg" ("  ${ERR}ERRO${R}  ${DIM}$msg${R}")
    throw
}
::PS_EXPORT_END
