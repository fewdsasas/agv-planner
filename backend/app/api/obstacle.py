from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.map import Map
from app.models.obstacle import Obstacle
from pydantic import BaseModel

router = APIRouter(prefix="/api/maps/{map_id}/obstacles", tags=["obstacles"])


class ObstacleCreate(BaseModel):
    x: float = 0.0
    y: float = 0.0
    width: float = 80.0
    height: float = 80.0
    rotation: float = 0.0


class ObstacleUpdate(BaseModel):
    x: float | None = None
    y: float | None = None
    width: float | None = None
    height: float | None = None
    rotation: float | None = None


@router.post("")
async def create_obstacle(map_id: int, data: ObstacleCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Map).where(Map.id == map_id))
    if not result.scalar_one_or_none():
        raise HTTPException(404, "地图不存在")
    o = Obstacle(map_id=map_id, **data.model_dump())
    db.add(o)
    await db.commit()
    await db.refresh(o)
    return o.to_dict()


@router.put("/{obstacle_id}")
async def update_obstacle(map_id: int, obstacle_id: int, data: ObstacleUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Obstacle).where(Obstacle.id == obstacle_id, Obstacle.map_id == map_id))
    o = result.scalar_one_or_none()
    if not o:
        raise HTTPException(404, "障碍物不存在")
    for field in ("x", "y", "width", "height", "rotation"):
        val = getattr(data, field, None)
        if val is not None:
            setattr(o, field, val)
    await db.commit()
    await db.refresh(o)
    return o.to_dict()


@router.delete("/{obstacle_id}")
async def delete_obstacle(map_id: int, obstacle_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Obstacle).where(Obstacle.id == obstacle_id, Obstacle.map_id == map_id))
    o = result.scalar_one_or_none()
    if not o:
        raise HTTPException(404, "障碍物不存在")
    await db.delete(o)
    await db.commit()
    return {"ok": True}
