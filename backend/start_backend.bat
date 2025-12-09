@echo off
REM 子非鱼后台一键启动脚本（Windows）
REM 位置：项目根目录（与 backend 同级）
REM 作用：进入 backend，创建/激活虚拟环境，安装依赖，并同时启动 uvicorn ASGI 服务 和 Celery worker
REM 使用的 Python 版本：请指向你要使用的 Python 3.9 解释器

REM 切换到当前脚本所在目录（项目根目录）
cd /d "%~dp0"

REM 进入 backend 目录
cd backend

echo ==============================
echo  子非鱼后台一键启动
echo  当前 backend 目录：%cd%
echo ==============================

REM ==============================
REM 1. 创建/激活虚拟环境
REM ==============================

REM 这里配置要使用的 Python 解释器（建议设置为 Python 3.9 的完整路径）
REM 示例：
REM   set "PYTHON_EXE=C:\Python39\python.exe"
REM   或者如果你安装了 py 启动器并配置了 3.9：
REM   set "PYTHON_EXE=py -3.9"
REM 默认先尝试 py -3.9，你可以按需要改成自己的路径
set "PYTHON_EXE=py -3.9"

REM 如果 venv 不存在，先创建虚拟环境
if not exist "venv\Scripts\python.exe" (
  echo.
  echo [步骤] 未检测到 venv，正在创建虚拟环境...
  %PYTHON_EXE% -m venv venv
  if errorlevel 1 (
    echo [错误] 创建虚拟环境失败，请确认已安装 Python 并在環境变量中。
    pause
    goto :EOF
  )
)

REM 激活虚拟环境
echo.
echo [步骤] 激活虚拟环境 venv...
call "venv\Scripts\activate.bat"
if errorlevel 1 (
  echo [错误] 激活虚拟环境失败，请检查 venv\Scripts\activate.bat 是否存在。
  pause
  goto :EOF
)

REM ==============================
REM 2. 安装依赖（仅首次或需要时）
REM ==============================

set DEPS_FLAG=.deps_installed

if exist "%DEPS_FLAG%" (
  echo.
  echo [步骤] 检测到已安装依赖（%DEPS_FLAG% 存在），跳过 pip install。
  echo        如需重新安装依赖，请删除 %DEPS_FLAG% 文件后重新运行本脚本。
) else (
  echo.
  echo [步骤] 未检测到依赖安装标记，开始安装 requirements.txt 中的依赖...
  pip install -r requirements.txt
  if errorlevel 1 (
    echo [错误] 依赖安装失败，请检查网络或 requirements.txt。
    pause
    goto :EOF
  )
  echo.> "%DEPS_FLAG%"
  echo [完成] 依赖安装完成，已创建标记文件 %DEPS_FLAG%。
)

REM ==============================
REM 3. 启动服务
REM ==============================

REM 启动 uvicorn（ASGI 服务）
echo.
echo [1/2] 启动 uvicorn ASGI 服务...
start "uvicorn - config.asgi" cmd /k "chcp 65001 >nul & set PYTHONIOENCODING=utf-8 & set PYTHONUTF8=1 & uvicorn config.asgi:application --host 0.0.0.0 --port 8000 --reload"

REM 启动 Celery worker
echo.
echo [2/2] 启动 Celery worker...
start "celery -A config worker" cmd /k "chcp 65001 >nul & set PYTHONIOENCODING=utf-8 & set PYTHONUTF8=1 & celery -A config worker -l info"

echo.
echo 所有服务已拉起（各自运行在单独的窗口中）。
echo 如果窗口立即关闭，请检查报错信息（依赖未安装、环境变量等）。
echo.
pause


