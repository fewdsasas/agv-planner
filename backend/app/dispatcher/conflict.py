import json
from typing import List, Dict, Tuple, Optional


class ReservationTable:
    def __init__(self):
        self._edge_reservations: Dict[int, List[Tuple[int, int, int]]] = {}
        self._node_reservations: Dict[int, List[Tuple[int, int, int]]] = {}

    def reserve(self, agv_id: int, path: List[Dict], start_time: int = 0, speed: float = 1.0) -> bool:
        path_node_ids = [p["node_id"] for p in path]
        time_per_edge = int(60.0 / speed)

        for i in range(len(path_node_ids) - 1):
            t_start = start_time + i * time_per_edge
            t_end = start_time + (i + 1) * time_per_edge
            source_id = path_node_ids[i]
            target_id = path_node_ids[i + 1]
            edge_key = (source_id, target_id)

            other = self._check_edge_conflict(edge_key, t_start, t_end, agv_id)
            if other is not None:
                return False

            other_node = self._check_node_conflict(source_id, t_start, t_end, agv_id)
            if other_node is not None:
                return False

            self._edge_reservations.setdefault(edge_key, []).append((t_start, t_end, agv_id))
            self._node_reservations.setdefault(source_id, []).append((t_start, t_end, agv_id))

        last_node = path_node_ids[-1]
        t_end_final = start_time + len(path_node_ids) * time_per_edge
        self._node_reservations.setdefault(last_node, []).append(
            (start_time + (len(path_node_ids) - 1) * time_per_edge, t_end_final, agv_id)
        )
        return True

    def release(self, agv_id: int):
        for key in list(self._edge_reservations.keys()):
            self._edge_reservations[key] = [r for r in self._edge_reservations[key] if r[2] != agv_id]
            if not self._edge_reservations[key]:
                del self._edge_reservations[key]
        for key in list(self._node_reservations.keys()):
            self._node_reservations[key] = [r for r in self._node_reservations[key] if r[2] != agv_id]
            if not self._node_reservations[key]:
                del self._node_reservations[key]

    def check_conflict(self, path: List[Dict], start_time: int, speed: float, exclude_agv_id: int = -1) -> Optional[int]:
        path_node_ids = [p["node_id"] for p in path]
        time_per_edge = int(60.0 / speed)

        for i in range(len(path_node_ids) - 1):
            t_start = start_time + i * time_per_edge
            t_end = start_time + (i + 1) * time_per_edge
            edge_key = (path_node_ids[i], path_node_ids[i + 1])

            other = self._check_edge_conflict(edge_key, t_start, t_end, exclude_agv_id)
            if other is not None:
                return other

            other_node = self._check_node_conflict(path_node_ids[i], t_start, t_end, exclude_agv_id)
            if other_node is not None:
                return other_node
        return None

    def _check_edge_conflict(self, edge_key: Tuple[int, int], t_start: int, t_end: int, exclude_agv: int) -> Optional[int]:
        for (rs, re, agv_id) in self._edge_reservations.get(edge_key, []):
            if agv_id == exclude_agv:
                continue
            if rs < t_end and re > t_start:
                return agv_id
        return None

    def _check_node_conflict(self, node_id: int, t_start: int, t_end: int, exclude_agv: int) -> Optional[int]:
        for (rs, re, agv_id) in self._node_reservations.get(node_id, []):
            if agv_id == exclude_agv:
                continue
            if rs < t_end and re > t_start:
                return agv_id
        return None
