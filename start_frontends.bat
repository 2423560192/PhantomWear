@echo off
chcp 65001 >nul
echo ========================================
echo    子非鱼 - 一键启动前端服务
echo ========================================
echo.

REM 获取脚本所在目录
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

echo [1/2] 正在启动用户端（端口 5173）...
start "子非鱼-用户端" cmd /k "cd /d %SCRIPT_DIR%frontend && npm run dev"

REM 等待一下，确保第一个服务启动
timeout /t 2 /nobreak >nul

echo [2/2] 正在启动管理员端（端口 5174）...
start "子非鱼-管理员端" cmd /k "cd /d %SCRIPT_DIR%admin-frontend && npm run dev"

echo.
echo ========================================
echo    启动完成！
echo ========================================
echo.
echo 用户端:     http://localhost:5173
echo 管理员端:   http://localhost:5174
echo.
echo 提示: 关闭窗口即可停止对应的服务
echo.

pause

