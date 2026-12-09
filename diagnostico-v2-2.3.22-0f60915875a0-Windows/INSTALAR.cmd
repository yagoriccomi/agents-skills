@echo off
setlocal
pushd "%~dp0" || exit /b 1
python -I -B -X utf8 instalar.py
set "resultado=%errorlevel%"
popd
pause
exit /b %resultado%
