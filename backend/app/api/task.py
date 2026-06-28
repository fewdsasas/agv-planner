import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.agv import Task, AGV
from app.planner.engine import build_graph, shortest_path
from app.models.map import Map
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class TaskCreate(BaseModel):
    agv_id: int
    start_node_id: int
    end_node_id: int


class TaskUpdate(BaseModel):
    status: str | None = None
    path: str | None = None


@router.get("")
async def list_tasks(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task))
    return [t.to_dict() for t in result.scalars().all()]


@router.post("")
async def create_task(data: TaskCreate, db: AsyncSession = Depends(get_db)):
    agv_result = await db.execute(select(AGV).where(AGV.id == data.agv_id))
    if not agv_result.scalar_one_or_none():
        raise HTTPException(404, "AGV不存在")
    t = Task(
        agv_id=data.agv_id,
        start_node_id=data.start_node_id,
        end_node_id=data.end_node_id,
    )
    db.add(t)
    await db.commit()
    await db.refresh(t)
    return t.to_dict()


@router.get("/{task_id}")
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == task_id))
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "任务不存在")
    return t.to_dict()


@router.put("/{task_id}")
async def update_task(task_id: int, data: TaskUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == task_id))
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "任务不存在")
    if data.status is not None:
        t.status = data.status
    if data.path is not None:
        t.path = data.path
    await db.commit()
    await db.refresh(t)
    return t.to_dict()


@router.delete("/{task_id}")
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Task).where(Task.id == task_id))
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "任务不存在")
    await db.delete(t)
    await db.commit()
    return {"ok": True}


class PlanRequest(BaseModel):
    map_id: int
    task_ids: List[int]


@router.post("/plan-multi")
async def plan_multi_tasks(data: PlanRequest, db: AsyncSession = Depends(get_db)):
    map_result = await db.execute(
        select(Map).where(Map.id == data.map_id).options(
            selectinload(Map.nodes), selectinload(Map.edges), selectinload(Map.obstacles)
        )
    )
    map_obj = map_result.scalar_one_or_none()
    if not map_obj:
        raise HTTPException(404, "地图不存在")
    G = build_graph(map_obj, obstacles=map_obj.obstacles)

    task_result = await db.execute(select(Task).where(Task.id.in_(data.task_ids)))
    tasks = task_result.scalars().all()
    if not tasks:
        raise HTTPException(404, "未找到任务")

    results = []
    for t in tasks:
        path, length = shortest_path(map_obj, t.start_node_id, t.end_node_id, obstacles=map_obj.obstacles)
        if path is None:
            raise HTTPException(400, f"任务{t.id}无可行路径")
        path_json = json.dumps([{"node_id": nid} for nid in path])
        t.path = path_json
        t.status = "已规划"
        results.append({"task_id": t.id, "path": path, "length": length})

    await db.commit()
    return results
