from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.map import Map
from app.models.agv import AGV, Task
from app.planner.engine import shortest_path, compute_edge_length

router = APIRouter(prefix="/api/plan", tags=["plan"])


@router.get("/shortest-path/{map_id}")
async def plan_shortest_path(map_id: int, start_node_id: int, end_node_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Map)
        .where(Map.id == map_id)
        .options(selectinload(Map.nodes), selectinload(Map.edges), selectinload(Map.obstacles))
    )
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(404, "地图不存在")
    path, length = shortest_path(m, start_node_id, end_node_id, obstacles=m.obstacles)
    if path is None:
        raise HTTPException(400, "无法找到路径")
    node_coords = []
    nodes = {n.id: n for n in m.nodes}
    for nid in path:
        node = nodes.get(nid)
        if node:
            node_coords.append({"node_id": nid, "x": node.x, "y": node.y, "name": node.name})
    return {"path": path, "length": length, "node_coords": node_coords}
