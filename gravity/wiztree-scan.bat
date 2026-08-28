@echo off
:: ============================================================
:: WIZTREE SCAN - relatorios direcionados para limpeza de disco
:: ============================================================
:: 1. Baixe o WizTree (portable ou instalado): https://diskanalyzer.com
:: 2. Ajuste WIZTREE_EXE abaixo para o caminho do wiztree64.exe
:: 3. Ajuste a lista de pastas do ComfyUI/antigos na secao COMFYUI
:: 4. Rode este .bat como Administrador (senao nao usa MFT, fica lento)
:: 5. Os CSVs vao para a pasta OUTPUT_DIR - abra qualquer um deles
::    direto dentro do WizTree (File > Open) para ver em treemap,
::    ou no Excel para ordenar/filtrar.
:: ============================================================

setlocal enabledelayedexpansion

set WIZTREE_EXE=C:\Programas\wiztree_4_32_portable\WizTree64.exe
set OUTPUT_DIR=C:\Temp\WizTreeScans

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

echo.
echo === Escaneando AppData\Local ===
"%WIZTREE_EXE%" "%LOCALAPPDATA%" /export="%OUTPUT_DIR%\AppDataLocal_%%d_%%t.csv" /admin=1 /sortoption=1

echo === Escaneando AppData\Roaming ===
"%WIZTREE_EXE%" "%APPDATA%" /export="%OUTPUT_DIR%\AppDataRoaming_%%d_%%t.csv" /admin=1 /sortoption=1

echo === Escaneando AppData\LocalLow ===
"%WIZTREE_EXE%" "%USERPROFILE%\AppData\LocalLow" /export="%OUTPUT_DIR%\AppDataLocalLow_%%d_%%t.csv" /admin=1 /sortoption=1

echo === Escaneando Documents ===
"%WIZTREE_EXE%" "%USERPROFILE%\Documents" /export="%OUTPUT_DIR%\Documents_%%d_%%t.csv" /admin=1 /sortoption=1

echo === Escaneando pasta do usuario inteira (Desktop, Downloads, .cache etc) ===
"%WIZTREE_EXE%" "%USERPROFILE%" /export="%OUTPUT_DIR%\UserProfile_%%d_%%t.csv" /admin=1 /sortoption=1 /filterexclude="%USERPROFILE%\AppData\"

:: ---------- COMFYUI: edite os caminhos abaixo para suas instalacoes reais ----------
echo.
echo === Escaneando instalacoes do ComfyUI (edite os caminhos no script) ===

if exist "D:\ComfyUI" (
    "%WIZTREE_EXE%" "D:\ComfyUI" /export="%OUTPUT_DIR%\ComfyUI_D_%%d_%%t.csv" /admin=1 /sortoption=1
)
if exist "C:\ComfyUI_old" (
    "%WIZTREE_EXE%" "C:\ComfyUI_old" /export="%OUTPUT_DIR%\ComfyUI_old_%%d_%%t.csv" /admin=1 /sortoption=1
)
:: adicione mais blocos "if exist ... wiztree64.exe ..." para cada instalacao antiga

:: ---------- Caches de dev especificos ----------
echo.
echo === Escaneando caches de dev (pip, npm, huggingface, torch, conda) ===

if exist "%LOCALAPPDATA%\pip\cache" (
    "%WIZTREE_EXE%" "%LOCALAPPDATA%\pip\cache" /export="%OUTPUT_DIR%\pipcache_%%d_%%t.csv" /admin=1 /sortoption=1
)
if exist "%USERPROFILE%\.cache\huggingface" (
    "%WIZTREE_EXE%" "%USERPROFILE%\.cache\huggingface" /export="%OUTPUT_DIR%\hfcache_%%d_%%t.csv" /admin=1 /sortoption=1
)
if exist "%USERPROFILE%\.cache\torch" (
    "%WIZTREE_EXE%" "%USERPROFILE%\.cache\torch" /export="%OUTPUT_DIR%\torchcache_%%d_%%t.csv" /admin=1 /sortoption=1
)
if exist "%USERPROFILE%\.conda\pkgs" (
    "%WIZTREE_EXE%" "%USERPROFILE%\.conda\pkgs" /export="%OUTPUT_DIR%\condapkgs_%%d_%%t.csv" /admin=1 /sortoption=1
)

echo.
echo ============================================================
echo Concluido. CSVs salvos em: %OUTPUT_DIR%
echo Abra qualquer CSV direto no WizTree (File - Open) para navegar
echo em treemap, ou no Excel/LibreOffice para ordenar por tamanho.
echo ============================================================
pause
