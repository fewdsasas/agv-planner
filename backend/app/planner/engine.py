import json
import math
from typing import List, Tuple, Dict, Optional

import networkx as nx

from app.models.map import Map, Node, Edge
from app.models.obstacle import Obstacle


def _line_intersects_rect(
    x1: float, y1: float, x2: float, y2: float,
    rx: float, ry: float, rw: float, rh: float,
) -> bool:
    def ccw(ax, ay, bx, by, cx, cy):
        return (cy - ay) * (bx - ax) > (by - ay) * (cx - ax)

    def seg_intersect(a, b, c, d):
        return ccw(a[0], a[1], c[0], c[1], d[0], d[1]) != ccw(b[0], b[1], c[0], c[1], d[0], d[1]) and ccw(a[0], a[1], b[0], b[1], c[0], c[1]) != ccw(a[0], a[1], b[0], b[1], d[0], d[1])

    def point_in_rect(px, py):
        return rx <= px <= rx + rw and ry <= py <= ry + rh

    if point_in_rect(x1, y1) or point_in_rect(x2, y2):
        return True

    rect_edges = [
        ((rx, ry), (rx + rw, ry)),
        ((rx + rw, ry), (rx + rw, ry + rh)),
        ((rx + rw, ry + rh), (rx, ry + rh)),
        ((rx, ry + rh), (rx, ry)),
    ]
    for ra, rb in rect_edges:
        if seg_intersect((x1, y1), (x2, y2), ra, rb):
            return True
    return False


def _edge_blocked_by_obstacle(edge: Edge, node_positions: Dict[int, Tuple[float, float]], obstacles: List[Obstacle]) -> bool:
    if obstacles is None:
        return False
    p1 = node_positions.get(edge.source_node_id)
    p2 = node_positions.get(edge.target_node_id)
    if not p1 or not p2:
        return True

    for o in obstacles:
        if _line_intersects_rect(p1[0], p1[1], p2[0], p2[1], o.x, o.y, o.width, o.height):
            return True
    return False


def build_graph(map_obj: Map, obstacles: Optional[List[Obstacle]] = None) -> nx.DiGraph:
    G = nx.DiGraph()
    node_positions = {}
    for node in map_obj.nodes:
        G.add_node(node.id)
        node_positions[node.id] = (node.x, node.y)
    nx.set_node_attributes(G, node_positions, "pos")

    if obstacles is None:
        obstacles = []

    for edge in map_obj.edges:
        if edge.direction in ("双向", "正向") and not _edge_blocked_by_obstacle(edge, node_positions, obstacles):
            G.add_edge(edge.source_node_id, edge.target_node_id, length=edge.length, max_speed=edge.max_speed, id=edge.id)
        if edge.direction in ("双向", "反向") and not _edge_blocked_by_obstacle(edge, node_positions, obstacles):
            G.add_edge(edge.target_node_id, edge.source_node_id, length=edge.length, max_speed=edge.max_speed, id=edge.id)

    return G


def shortest_path(
    map_obj: Map, start_node_id: int, end_node_id: int,
    obstacles: Optional[List[Obstacle]] = None,
) -> Tuple[Optional[List[int]], Optional[float]]:
    G = build_graph(map_obj, obstacles)
    try:
        path = nx.shortest_path(G, source=start_node_id, target=end_node_id, weight="length")
        length = sum(
            G[path[i]][path[i + 1]]["length"] for i in range(len(path) - 1)
        )
        return path, length
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None, None


def compute_edge_length(map_obj: Map, source_id: int, target_id: int) -> float:
    nodes = {n.id: n for n in map_obj.nodes}
    s = nodes.get(source_id)
    t = nodes.get(target_id)
    if s and t:
        dx = s.x - t.x
        dy = s.y - t.y
        return math.sqrt(dx * dx + dy * dy) * map_obj.pixel_scale / 100.0
    return 0.0
