@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
  echo [ERRO] Python launcher "py" nao foi encontrado.
  pause
  exit /b 1
)

echo ============================================================
echo  TEXT AND SYMBOL REMOVER - ComfyUI batch
echo  Entrada: %CD%\input
echo  Saida:   %CD%\output\final
echo ============================================================
echo.

py -3 "%CD%\automation\run_batch.py" %*
set "RUN_EXIT=%ERRORLEVEL%"

echo.
if not "%RUN_EXIT%"=="0" (
  echo [ERRO] O lote terminou com codigo %RUN_EXIT%.
) else (
  echo [OK] Lote concluido. Revise as imagens em output\final.
)
pause
exit /b %RUN_EXIT%
