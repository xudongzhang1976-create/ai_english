@echo off
echo 启动AI英语学习系统...

REM 启动后端
cd backend
start cmd /k "venv\Scripts\activate && python run.py"

REM 等待2秒
timeout /t 2

REM 启动前端
cd ..\frontend
start cmd /k "npm run dev"

echo 系统启动完成！
echo 后端地址: http://localhost:5000
echo 前端地址: http://localhost:5173
pause