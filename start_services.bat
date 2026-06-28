@echo off
start "backend" /B python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
cd /d "C:\Users\pc\Desktop\项目\新建文件夹 (3)\agv-planner\frontend"
start "frontend" /B node "C:\Users\pc\Desktop\项目\新建文件夹 (3)\agv-planner\frontend\node_modules\vite\bin\vite.js" --host 0.0.0.0 --port 5173
echo Services started.
