from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.agv import AGV
from pydantic import BaseModel

router = APIRouter(prefix="/api/agvs", tags=["agvs"])


class AGVCreate(BaseModel):
    name: str = ""
    speed: float = 1.0


class AGVUpdate(BaseModel):
    name: str | None = None
    status: str | None = None
    current_node_id: int | None = None
    current_x: float | None = None
    current_y: float | None = None
    speed: float | None = None
    battery: float | None = None


@router.get("")
async def list_agvs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AGV))
    return [a.to_dict() for a in result.scalars().all()]


@router.post("")
async def create_agv(data: AGVCreate, db: AsyncSession = Depends(get_db)):
    a = AGV(name=data.name, speed=data.speed)
    db.add(a)
    await db.commit()
    await db.refresh(a)
    return a.to_dict()


@router.get("/{agv_id}")
async def get_agv(agv_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AGV).where(AGV.id == agv_id))
    a = result.scalar_one_or_none()
    if not a:
        raise HTTPException(404, "AGV不存在")
    return a.to_dict()


@router.put("/{agv_id}")
async def update_agv(agv_id: int, data: AGVUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AGV).where(AGV.id == agv_id))
    a = result.scalar_one_or_none()
    if not a:
        raise HTTPException(404, "AGV不存在")
    if data.name is not None:
        a.name = data.name
    if data.status is not None:
        a.status = data.status
    if data.current_node_id is not None:
        a.current_node_id = data.current_node_id
    if data.current_x is not None:
        a.current_x = data.current_x
    if data.current_y is not None:
        a.current_y = data.current_y
    if data.speed is not None:
        a.speed = data.speed
    if data.battery is not None:
        a.battery = data.battery
    await db.commit()
    await db.refresh(a)
    return a.to_dict()


@router.delete("/{agv_id}")
async def delete_agv(agv_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AGV).where(AGV.id == agv_id))
    a = result.scalar_one_or_none()
    if not a:
        raise HTTPException(404, "AGV不存在")
    await db.delete(a)
    await db.commit()
    return {"ok": True}
