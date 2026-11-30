@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
set "LINGHU_NODE=node"
where node >nul 2>nul
if not errorlevel 1 goto launch
set "LINGHU_NODE=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe"
if not exist "%LINGHU_NODE%" goto missing

:launch
if not exist "scripts\build-independent.mjs" goto serve
"%LINGHU_NODE%" "scripts\build-independent.mjs"
if errorlevel 1 goto failed

:serve
"%LINGHU_NODE%" "scripts\serve-independent.mjs" --open-browser
if errorlevel 1 goto failed
popd
exit /b 0

:missing
echo 请先安装 Node.js 22 或更新版本。

:failed
popd
pause
exit /b 1
