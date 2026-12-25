@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
docker info >nul 2>&1 || goto docker_off
docker compose version >nul 2>&1 || goto docker_off
if not exist ".env.demo" (
  powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $bytes=New-Object byte[] 32; $rng=[Security.Cryptography.RandomNumberGenerator]::Create(); $rng.GetBytes($bytes); $rng.Dispose(); $file=[IO.File]::Open('.env.demo',[IO.FileMode]::CreateNew); try { $hex=[BitConverter]::ToString($bytes).Replace('-','').ToLowerInvariant(); $file.Write([Text.Encoding]::ASCII.GetBytes($hex),0,64) } finally { $file.Dispose() }" || goto failed
)
set "DJ_PASSWORD="
set /p DJ_PASSWORD=<".env.demo"
if not defined DJ_PASSWORD goto failed
docker compose -f compose.yaml --profile full up -d --build --wait || goto failed
echo DASHJUS disponivel em http://127.0.0.1:8080
start "" "http://127.0.0.1:8080"
exit /b 0
:docker_off
echo Abra o Docker Desktop com conteineres Linux e tente novamente.
pause
exit /b 1
:failed
echo Falha ao iniciar. Confira a conexao e as portas 8080 e 55433.
pause
exit /b 1
