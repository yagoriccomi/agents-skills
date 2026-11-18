@echo off
REM ============================================================
REM  Consolidacao de Apuracao PIS e COFINS  (lancador)
REM  Coloque este .bat NA PASTA que contem as subpastas Exemplo\
REM  e Teste\ e de duplo-clique. Ele processa ESSA pasta (entrada
REM  e saida do .xlsx) e chama o motor consolidar_pis_cofins.py.
REM  O log e gravado junto do .py (com cliente + data).
REM ============================================================
chcp 65001 >nul

REM Pasta de DADOS = onde este .bat esta. %~dp0 termina com '\'; removemos a
REM barra final para o caminho NAO chegar ao Python como "...\" (o \" vira aspa
REM escapada e corromperia o caminho).
set "PASTA_BASE=%~dp0"
if "%PASTA_BASE:~-1%"=="\" set "PASTA_BASE=%PASTA_BASE:~0,-1%"

REM Motor (.py): procura primeiro AO LADO do .bat; se nao houver, usa a raiz do
REM projeto (fonte unica).
set "SCRIPT=%~dp0consolidar_pis_cofins.py"
if not exist "%SCRIPT%" set "SCRIPT=T:\Script Consolidar PIS e COFINS\consolidar_pis_cofins.py"

if not exist "%SCRIPT%" (
    echo [ERRO] consolidar_pis_cofins.py nao encontrado.
    echo   Procurado ao lado do .bat e na raiz do projeto:
    echo   "T:\Script Consolidar PIS e COFINS\consolidar_pis_cofins.py"
    echo.
    pause
    exit /b 1
)

echo Consolidando PIS e COFINS na pasta:
echo   "%PASTA_BASE%"
echo Motor: "%SCRIPT%"
echo.

python "%SCRIPT%" "%PASTA_BASE%"
set CODIGO=%ERRORLEVEL%

echo.
if "%CODIGO%"=="0" (
    echo Concluido com sucesso. Abra o arquivo gerado no Excel para recalcular os totais.
) else (
    echo ATENCAO: o script terminou com erro ^(codigo %CODIGO%^). Verifique o LOG.
)

echo.
pause
