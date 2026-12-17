@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo Arquivos que vao subir:
git status --short
echo.

set "msg="
set /p "msg=Mensagem do commit (Enter vazio cancela): "
if not defined msg goto fim

echo.
echo [1/3] git add .
git add . || goto erro
echo [2/3] git commit
git commit -m "%msg%" || goto erro
echo [3/3] git push
git push || goto erro
echo.
echo Pronto, esta no GitHub.
goto fim

:erro
echo.
echo Parou no passo acima. Leia a mensagem de erro.

:fim
pause
