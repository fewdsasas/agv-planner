import asyncio
import json
import math
import random
import time
from typing import List, Optional, Callable


class AGVSimulator:
    def __init__(self, agv_id: int, name: str, speed: float = 1.0):
        self.agv_id = agv_id
        self.name = name
        self.speed = speed
        self.x = 0.0
        self.y = 0.0
        self.status = "空闲"
        self.path: List[dict] = []
        self.path_index = 0
        self.task_id: Optional[int] = None
        self.battery = 100.0
        self._running = False
        self._paused = False
        self._on_position: Optional[Callable] = None

    def set_path(self, path: List[dict], task_id: int):
        self.path = path
        self.path_index = 0
        self.task_id = task_id
        self.status = "运行中"
        if path:
            self.x = path[0]["x"]
            self.y = path[0]["y"]

    def set_position_callback(self, cb: Callable):
        self._on_position = cb

    def pause(self):
        self._paused = True
        self.status = "暂停"

    def resume(self):
        self._paused = False
        self.status = "运行中"

    def cancel(self):
        self.path = []
        self.path_index = 0
        self.task_id = None
        self.status = "空闲"
        self._paused = False

    async def run(self, interval: float = 0.1):
        self._running = True
        while self._running:
            if self.status == "空闲" or self._paused or not self.path:
                await asyncio.sleep(interval)
                continue

            if self.path_index >= len(self.path) - 1:
                self.status = "空闲"
                self.path = []
                self.path_index = 0
                self.task_id = None
                continue

            current = self.path[self.path_index]
            next_pt = self.path[self.path_index + 1]
            dx = next_pt["x"] - current["x"]
            dy = next_pt["y"] - current["y"]
            dist = math.sqrt(dx * dx + dy * dy)

            if dist < 0.5:
                self.path_index += 1
                continue

            step = self.speed * interval * 10
            ratio = step / dist if dist > 0 else 1.0
            self.x += dx * ratio
            self.y += dy * ratio
            self.battery -= 0.001

            if self._on_position:
                self._on_position(self.agv_id, self.x, self.y, self.status, self.task_id)

            if abs(self.x - next_pt["x"]) < 1 and abs(self.y - next_pt["y"]) < 1:
                self.x = next_pt["x"]
                self.y = next_pt["y"]
                self.path_index += 1

            await asyncio.sleep(interval)

    def stop(self):
        self._running = False


class SimulatorManager:
    def __init__(self):
        self.agvs: dict[int, AGVSimulator] = {}

    def add_agv(self, agv_id: int, name: str, speed: float = 1.0):
        sim = AGVSimulator(agv_id, name, speed)
        self.agvs[agv_id] = sim
        return sim

    def remove_agv(self, agv_id: int):
        if agv_id in self.agvs:
            self.agvs[agv_id].stop()
            del self.agvs[agv_id]

    async def start_all(self):
        tasks = [agv.run() for agv in self.agvs.values()]
        await asyncio.gather(*tasks)

    def stop_all(self):
        for agv in self.agvs.values():
            agv.stop()

    def get_status(self) -> list[dict]:
        return [
            {
                "agv_id": agv.agv_id,
                "name": agv.name,
                "x": agv.x,
                "y": agv.y,
                "status": agv.status,
                "battery": round(agv.battery, 1),
                "task_id": agv.task_id,
            }
            for agv in self.agvs.values()
        ]
