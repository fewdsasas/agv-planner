from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.map import Map, Node, Edge
from pydantic import BaseModel

router = APIRouter(prefix="/api/maps", tags=["maps"])


class NodeCreate(BaseModel):
    name: str = ""
    x: float
    y: float
    node_type: str = "普通"


class NodeUpdate(BaseModel):
    name: str | None = None
    x: float | None = None
    y: float | None = None
    node_type: str | None = None


class EdgeCreate(BaseModel):
    source_node_id: int
    target_node_id: int
    length: float = 0.0
    max_speed: float = 1.0
    direction: str = "双向"


class EdgeUpdate(BaseModel):
    length: float | None = None
    max_speed: float | None = None
    direction: str | None = None


class MapCreate(BaseModel):
    name: str = "未命名地图"
    pixel_scale: float = 1.0


class MapUpdate(BaseModel):
    name: str | None = None
    pixel_scale: float | None = None


@router.get("")
async def list_maps(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Map))
    maps = result.scalars().all()
    return [{"id": m.id, "name": m.name, "pixel_scale": m.pixel_scale, "updated_at": m.updated_at.isoformat() if m.updated_at else None} for m in maps]


@router.post("")
async def create_map(data: MapCreate, db: AsyncSession = Depends(get_db)):
    m = Map(name=data.name, pixel_scale=data.pixel_scale)
    db.add(m)
    await db.commit()
    await db.refresh(m)
    return m.to_dict()


@router.get("/{map_id}")
async def get_map(map_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Map)
        .where(Map.id == map_id)
        .options(selectinload(Map.nodes), selectinload(Map.edges), selectinload(Map.obstacles))
    )
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "地图不存在")
    return m.to_dict(with_relations=True)


@router.put("/{map_id}")
async def update_map(map_id: int, data: MapUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Map).where(Map.id == map_id))
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "地图不存在")
    if data.name is not None:
        m.name = data.name
    if data.pixel_scale is not None:
        m.pixel_scale = data.pixel_scale
    await db.commit()
    await db.refresh(m)
    return m.to_dict()


@router.delete("/{map_id}")
async def delete_map(map_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Map).where(Map.id == map_id))
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "地图不存在")
    await db.delete(m)
    await db.commit()
    return {"ok": True}


@router.post("/{map_id}/nodes")
async def add_node(map_id: int, data: NodeCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Map).where(Map.id == map_id))
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "地图不存在")
    n = Node(map_id=map_id, name=data.name, x=data.x, y=data.y, node_type=data.node_type)
    db.add(n)
    await db.commit()
    await db.refresh(n)
    return n.to_dict()


@router.put("/{map_id}/nodes/{node_id}")
async def update_node(map_id: int, node_id: int, data: NodeUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Node).where(Node.id == node_id, Node.map_id == map_id))
    n = result.scalar_one_or_none()
    if not n:
        raise HTTPException(404, "节点不存在")
    if data.name is not None:
        n.name = data.name
    if data.x is not None:
        n.x = data.x
    if data.y is not None:
        n.y = data.y
    if data.node_type is not None:
        n.node_type = data.node_type
    await db.commit()
    await db.refresh(n)
    return n.to_dict()


@router.delete("/{map_id}/nodes/{node_id}")
async def delete_node(map_id: int, node_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Node).where(Node.id == node_id, Node.map_id == map_id))
    n = result.scalar_one_or_none()
    if not n:
        raise HTTPException(404, "节点不存在")
    await db.execute(delete(Edge).where((Edge.source_node_id == node_id) | (Edge.target_node_id == node_id)))
    await db.delete(n)
    await db.commit()
    return {"ok": True}


@router.post("/{map_id}/edges")
async def add_edge(map_id: int, data: EdgeCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Map).where(Map.id == map_id))
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "地图不存在")
    e = Edge(
        map_id=map_id,
        source_node_id=data.source_node_id,
        target_node_id=data.target_node_id,
        length=data.length,
        max_speed=data.max_speed,
        direction=data.direction,
    )
    db.add(e)
    await db.commit()
    await db.refresh(e)
    return e.to_dict()


@router.put("/{map_id}/edges/{edge_id}")
async def update_edge(map_id: int, edge_id: int, data: EdgeUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Edge).where(Edge.id == edge_id, Edge.map_id == map_id))
    e = result.scalar_one_or_none()
    if not e:
        raise HTTPException(404, "边不存在")
    if data.length is not None:
        e.length = data.length
    if data.max_speed is not None:
        e.max_speed = data.max_speed
    if data.direction is not None:
        e.direction = data.direction
    await db.commit()
    await db.refresh(e)
    return e.to_dict()


@router.delete("/{map_id}/edges/{edge_id}")
async def delete_edge(map_id: int, edge_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Edge).where(Edge.id == edge_id, Edge.map_id == map_id))
    e = result.scalar_one_or_none()
    if not e:
        raise HTTPException(404, "边不存在")
    await db.delete(e)
    await db.commit()
    return {"ok": True}


@router.post("/{map_id}/export")
async def export_map(map_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Map)
        .where(Map.id == map_id)
        .options(selectinload(Map.nodes), selectinload(Map.edges), selectinload(Map.obstacles))
    )
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "地图不存在")
    return m.to_dict(with_relations=True)
