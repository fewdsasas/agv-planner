import subprocess
import sys
import os
import time

BASE = os.path.dirname(os.path.abspath(__file__))

# Start backend
backend_cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
subprocess.Popen(
    backend_cmd,
    cwd=os.path.join(BASE, "backend"),
    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)

# Start frontend
frontend_cmd = [
    r"C:\Program Files\nodejs\node.exe",
    os.path.join(BASE, "frontend", "node_modules", "vite", "bin", "vite.js"),
    "--host", "0.0.0.0",
    "--port", "5173",
]
env = os.environ.copy()
env["PATH"] = r"C:\Program Files\nodejs;" + env.get("PATH", "")
subprocess.Popen(
    frontend_cmd,
    cwd=os.path.join(BASE, "frontend"),
    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    env=env,
)

print("Services started. Waiting for backend...")
time.sleep(4)
import urllib.request
try:
    r = urllib.request.urlopen("http://127.0.0.1:8000/api/health")
    print("Backend OK:", r.read().decode())
except Exception as e:
    print("Backend check failed:", e)

print("Waiting for frontend...")
time.sleep(4)
try:
    r = urllib.request.urlopen("http://127.0.0.1:5173")
    print("Frontend OK:", r.status)
except Exception as e:
    print("Frontend check failed:", e)

print("\nhttp://localhost:5173")
