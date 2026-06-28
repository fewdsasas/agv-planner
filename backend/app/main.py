from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.api import map as map_api
from app.api import plan as plan_api
from app.api import agv as agv_api
from app.api import task as task_api
from app.dispatcher import router as dispatch_api
from app.api import obstacle as obstacle_api


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for conn in self.active_connections:
            try:
                await conn.send_json(message)
            except Exception:
                pass


manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(map_api.router)
app.include_router(plan_api.router)
app.include_router(agv_api.router)
app.include_router(task_api.router)
app.include_router(dispatch_api.router)
app.include_router(obstacle_api.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)



def broadcast_agv_position(agv_id: int, x: float, y: float, status: str):
    import asyncio
    asyncio.create_task(
        manager.broadcast({
            "type": "agv_position",
            "agv_id": agv_id,
            "x": x,
            "y": y,
            "status": status,
            "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
        })
    )
