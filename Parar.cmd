@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "DJ_PASSWORD="
set /p DJ_PASSWORD=<".env.demo"
if not defined DJ_PASSWORD goto failed
docker compose -f compose.yaml --profile full stop || goto failed
echo DASHJUS parado. Os dados locais foram preservados.
exit /b 0
:failed
echo Confira se o Docker Desktop esta aberto e se esta e a pasta de instalacao.
pause
exit /b 1
