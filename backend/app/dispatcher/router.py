import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.map import Map
from app.models.agv import AGV, Task
from app.planner.engine import build_graph, shortest_path
from app.dispatcher.conflict import ReservationTable
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/api/dispatch", tags=["dispatch"])

_reservation_table = ReservationTable()


class DispatchRequest(BaseModel):
    map_id: int
    task_ids: List[int]


@router.post("")
async def dispatch_tasks(data: DispatchRequest, db: AsyncSession = Depends(get_db)):
    map_result = await db.execute(
        select(Map).where(Map.id == data.map_id).options(
            selectinload(Map.nodes), selectinload(Map.edges), selectinload(Map.obstacles)
        )
    )
    map_obj = map_result.scalar_one_or_none()
    if not map_obj:
        raise HTTPException(404, "地图不存在")

    task_result = await db.execute(select(Task).where(Task.id.in_(data.task_ids)))
    tasks = task_result.scalars().all()
    if not tasks:
        raise HTTPException(404, "未找到任务")

    G = build_graph(map_obj, obstacles=map_obj.obstacles)
    results = []
    current_time = 0

    for t in tasks:
        path, length = shortest_path(map_obj, t.start_node_id, t.end_node_id, obstacles=map_obj.obstacles)
        if path is None:
            raise HTTPException(400, f"任务{t.id}无可行路径")

        agv_result = await db.execute(select(AGV).where(AGV.id == t.agv_id))
        agv = agv_result.scalar_one_or_none()
        speed = agv.speed if agv else 1.0

        path_dicts = [{"node_id": nid} for nid in path]
        path_json = json.dumps(path_dicts)

        offset = 0
        max_offset = 120
        while offset < max_offset:
            conflict = _reservation_table.check_conflict(path_dicts, current_time + offset, speed, t.agv_id)
            if conflict is None:
                break
            offset += 5

        if offset >= max_offset:
            raise HTTPException(409, f"任务{t.id}无法避开冲突")

        _reservation_table.reserve(t.agv_id, path_dicts, current_time + offset, speed)
        t.path = path_json
        t.status = "执行中"

        time_per_edge = int(60.0 / speed)
        duration = len(path) * time_per_edge

        results.append({
            "task_id": t.id,
            "agv_id": t.agv_id,
            "path": path,
            "length": length,
            "start_time": current_time + offset,
            "estimated_duration": duration,
        })
        current_time = current_time + offset + duration

    await db.commit()
    return results


@router.post("/release/{agv_id}")
async def release_agv(agv_id: int):
    _reservation_table.release(agv_id)
    return {"ok": True}
