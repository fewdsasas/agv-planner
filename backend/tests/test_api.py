import pytest
from httpx import AsyncClient


class TestHealth:
    async def test_health(self, client: AsyncClient):
        r = await client.get("/api/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


class TestMaps:
    async def test_create_map(self, client: AsyncClient):
        r = await client.post("/api/maps", json={"name": "测试地图", "pixel_scale": 2.5})
        assert r.status_code == 200
        d = r.json()
        assert d["name"] == "测试地图"
        assert d["pixel_scale"] == 2.5
        assert "id" in d

    async def test_list_maps(self, client: AsyncClient):
        await client.post("/api/maps", json={"name": "Map1", "pixel_scale": 1.0})
        await client.post("/api/maps", json={"name": "Map2", "pixel_scale": 2.0})
        r = await client.get("/api/maps")
        assert r.status_code == 200
        data = r.json()
        assert len(data) == 2

    async def test_get_map(self, client: AsyncClient):
        create = await client.post("/api/maps", json={"name": "GetTest", "pixel_scale": 1.0})
        map_id = create.json()["id"]
        r = await client.get(f"/api/maps/{map_id}")
        assert r.status_code == 200
        assert r.json()["name"] == "GetTest"

    async def test_get_map_not_found(self, client: AsyncClient):
        r = await client.get("/api/maps/9999")
        assert r.status_code == 404

    async def test_update_map(self, client: AsyncClient):
        create = await client.post("/api/maps", json={"name": "Old", "pixel_scale": 1.0})
        map_id = create.json()["id"]
        r = await client.put(f"/api/maps/{map_id}", json={"name": "New"})
        assert r.status_code == 200
        assert r.json()["name"] == "New"

    async def test_delete_map(self, client: AsyncClient):
        create = await client.post("/api/maps", json={"name": "DeleteMe", "pixel_scale": 1.0})
        map_id = create.json()["id"]
        r = await client.delete(f"/api/maps/{map_id}")
        assert r.status_code == 200
        r = await client.get(f"/api/maps/{map_id}")
        assert r.status_code == 404


class TestNodes:
    async def _create_map(self, client):
        r = await client.post("/api/maps", json={"name": "NodeTest", "pixel_scale": 1.0})
        return r.json()["id"]

    async def test_add_node(self, client: AsyncClient):
        map_id = await self._create_map(client)
        r = await client.post(f"/api/maps/{map_id}/nodes", json={"name": "A", "x": 100, "y": 200})
        assert r.status_code == 200
        d = r.json()
        assert d["name"] == "A"
        assert d["x"] == 100
        assert d["y"] == 200

    async def test_update_node(self, client: AsyncClient):
        map_id = await self._create_map(client)
        cr = await client.post(f"/api/maps/{map_id}/nodes", json={"name": "A", "x": 0, "y": 0})
        node_id = cr.json()["id"]
        r = await client.put(f"/api/maps/{map_id}/nodes/{node_id}", json={"x": 300, "y": 400})
        assert r.status_code == 200
        assert r.json()["x"] == 300

    async def test_delete_node(self, client: AsyncClient):
        map_id = await self._create_map(client)
        cr = await client.post(f"/api/maps/{map_id}/nodes", json={"name": "A", "x": 0, "y": 0})
        node_id = cr.json()["id"]
        r = await client.delete(f"/api/maps/{map_id}/nodes/{node_id}")
        assert r.status_code == 200


class TestEdges:
    async def _create_map_with_nodes(self, client):
        map_id = (await client.post("/api/maps", json={"name": "EdgeTest", "pixel_scale": 1.0})).json()["id"]
        n1 = (await client.post(f"/api/maps/{map_id}/nodes", json={"name": "A", "x": 0, "y": 0})).json()["id"]
        n2 = (await client.post(f"/api/maps/{map_id}/nodes", json={"name": "B", "x": 100, "y": 0})).json()["id"]
        return map_id, n1, n2

    async def test_add_edge(self, client: AsyncClient):
        map_id, n1, n2 = await self._create_map_with_nodes(client)
        r = await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n1, "target_node_id": n2, "length": 100, "direction": "双向"})
        assert r.status_code == 200
        assert r.json()["length"] == 100

    async def test_update_edge(self, client: AsyncClient):
        map_id, n1, n2 = await self._create_map_with_nodes(client)
        cr = await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n1, "target_node_id": n2, "length": 50})
        edge_id = cr.json()["id"]
        r = await client.put(f"/api/maps/{map_id}/edges/{edge_id}", json={"length": 200})
        assert r.status_code == 200
        assert r.json()["length"] == 200

    async def test_delete_edge(self, client: AsyncClient):
        map_id, n1, n2 = await self._create_map_with_nodes(client)
        cr = await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n1, "target_node_id": n2, "length": 50})
        edge_id = cr.json()["id"]
        r = await client.delete(f"/api/maps/{map_id}/edges/{edge_id}")
        assert r.status_code == 200


class TestShortestPath:
    async def test_shortest_path(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "PathTest", "pixel_scale": 1.0})).json()["id"]
        n1 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 0, "y": 0})).json()["id"]
        n2 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 100, "y": 0})).json()["id"]
        n3 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 200, "y": 0})).json()["id"]
        n4 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 300, "y": 0})).json()["id"]
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n1, "target_node_id": n2, "length": 100})
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n2, "target_node_id": n3, "length": 100})
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n3, "target_node_id": n4, "length": 100})
        r = await client.get(f"/api/plan/shortest-path/{map_id}", params={"start_node_id": n1, "end_node_id": n4})
        assert r.status_code == 200
        d = r.json()
        assert d["path"] == [n1, n2, n3, n4]

    async def test_no_path(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "NoPath", "pixel_scale": 1.0})).json()["id"]
        n1 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 0, "y": 0})).json()["id"]
        n2 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 100, "y": 0})).json()["id"]
        r = await client.get(f"/api/plan/shortest-path/{map_id}", params={"start_node_id": n1, "end_node_id": n2})
        assert r.status_code == 400


class TestAGVs:
    async def test_create_agv(self, client: AsyncClient):
        r = await client.post("/api/agvs", json={"name": "AGV-01", "speed": 1.5})
        assert r.status_code == 200
        d = r.json()
        assert d["name"] == "AGV-01"
        assert d["speed"] == 1.5
        assert d["status"] == "空闲"

    async def test_list_agvs(self, client: AsyncClient):
        await client.post("/api/agvs", json={"name": "A1"})
        await client.post("/api/agvs", json={"name": "A2"})
        r = await client.get("/api/agvs")
        assert len(r.json()) == 2

    async def test_update_agv(self, client: AsyncClient):
        cr = await client.post("/api/agvs", json={"name": "AGV-X"})
        agv_id = cr.json()["id"]
        r = await client.put(f"/api/agvs/{agv_id}", json={"status": "运行中", "current_x": 150, "current_y": 200})
        assert r.status_code == 200
        d = r.json()
        assert d["status"] == "运行中"
        assert d["current_x"] == 150

    async def test_delete_agv(self, client: AsyncClient):
        cr = await client.post("/api/agvs", json={"name": "DeleteMe"})
        agv_id = cr.json()["id"]
        r = await client.delete(f"/api/agvs/{agv_id}")
        assert r.status_code == 200
        r = await client.get(f"/api/agvs/{agv_id}")
        assert r.status_code == 404


class TestTasks:
    async def _create_agv(self, client):
        r = await client.post("/api/agvs", json={"name": "TaskAGV"})
        return r.json()["id"]

    async def test_create_task(self, client: AsyncClient):
        agv_id = await self._create_agv(client)
        r = await client.post("/api/tasks", json={"agv_id": agv_id, "start_node_id": 1, "end_node_id": 5})
        assert r.status_code == 200
        d = r.json()
        assert d["agv_id"] == agv_id
        assert d["status"] == "待规划"

    async def test_list_tasks(self, client: AsyncClient):
        agv_id = await self._create_agv(client)
        await client.post("/api/tasks", json={"agv_id": agv_id, "start_node_id": 1, "end_node_id": 2})
        await client.post("/api/tasks", json={"agv_id": agv_id, "start_node_id": 3, "end_node_id": 4})
        r = await client.get("/api/tasks")
        assert len(r.json()) == 2

    async def test_update_task(self, client: AsyncClient):
        agv_id = await self._create_agv(client)
        cr = await client.post("/api/tasks", json={"agv_id": agv_id, "start_node_id": 1, "end_node_id": 2})
        task_id = cr.json()["id"]
        r = await client.put(f"/api/tasks/{task_id}", json={"status": "已规划"})
        assert r.status_code == 200
        assert r.json()["status"] == "已规划"

    async def test_delete_task(self, client: AsyncClient):
        agv_id = await self._create_agv(client)
        cr = await client.post("/api/tasks", json={"agv_id": agv_id, "start_node_id": 1, "end_node_id": 2})
        task_id = cr.json()["id"]
        r = await client.delete(f"/api/tasks/{task_id}")
        assert r.status_code == 200


class TestPlanMulti:
    async def test_plan_multi_success(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "MultiPlan", "pixel_scale": 1.0})).json()["id"]
        n1 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 0, "y": 0})).json()["id"]
        n2 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 100, "y": 0})).json()["id"]
        n3 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 200, "y": 0})).json()["id"]
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n1, "target_node_id": n2, "length": 100})
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n2, "target_node_id": n3, "length": 100})
        agv_id = (await client.post("/api/agvs", json={"name": "Robot"})).json()["id"]
        t1 = (await client.post("/api/tasks", json={"agv_id": agv_id, "start_node_id": n1, "end_node_id": n3})).json()["id"]
        r = await client.post("/api/tasks/plan-multi", json={"map_id": map_id, "task_ids": [t1]})
        assert r.status_code == 200
        result = r.json()
        assert len(result) == 1
        assert result[0]["task_id"] == t1
        assert len(result[0]["path"]) == 3


class TestDispatch:
    async def test_dispatch(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "DispatchTest", "pixel_scale": 1.0})).json()["id"]
        n1 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 0, "y": 0})).json()["id"]
        n2 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 100, "y": 0})).json()["id"]
        n3 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 200, "y": 0})).json()["id"]
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n1, "target_node_id": n2, "length": 100})
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n2, "target_node_id": n3, "length": 100})
        agv_id = (await client.post("/api/agvs", json={"name": "Robot-1", "speed": 1.0})).json()["id"]
        t1 = (await client.post("/api/tasks", json={"agv_id": agv_id, "start_node_id": n1, "end_node_id": n3})).json()["id"]
        r = await client.post("/api/dispatch", json={"map_id": map_id, "task_ids": [t1]})
        assert r.status_code == 200
        d = r.json()
        assert len(d) == 1
        assert d[0]["task_id"] == t1
        assert d[0]["start_time"] >= 0

    async def test_dispatch_conflict(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "ConflictTest", "pixel_scale": 1.0})).json()["id"]
        n1 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 0, "y": 0})).json()["id"]
        n2 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 100, "y": 0})).json()["id"]
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n1, "target_node_id": n2, "length": 100})
        agv1 = (await client.post("/api/agvs", json={"name": "R1", "speed": 1.0})).json()["id"]
        agv2 = (await client.post("/api/agvs", json={"name": "R2", "speed": 1.0})).json()["id"]
        t1 = (await client.post("/api/tasks", json={"agv_id": agv1, "start_node_id": n1, "end_node_id": n2})).json()["id"]
        t2 = (await client.post("/api/tasks", json={"agv_id": agv2, "start_node_id": n1, "end_node_id": n2})).json()["id"]
        r = await client.post("/api/dispatch", json={"map_id": map_id, "task_ids": [t1, t2]})
        assert r.status_code == 200
        d = r.json()
        assert len(d) == 2
        assert d[1]["start_time"] > d[0]["start_time"]


class TestObstacles:
    async def test_create_obstacle(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "ObsTest", "pixel_scale": 1.0})).json()["id"]
        r = await client.post(f"/api/maps/{map_id}/obstacles", json={"x": 200, "y": 300, "width": 80, "height": 80})
        assert r.status_code == 200
        d = r.json()
        assert d["x"] == 200
        assert d["y"] == 300
        assert d["width"] == 80
        assert d["height"] == 80

    async def test_create_obstacle_map_not_found(self, client: AsyncClient):
        r = await client.post("/api/maps/9999/obstacles", json={"x": 0, "y": 0})
        assert r.status_code == 404

    async def test_obstacle_appears_in_map(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "ObsInMap", "pixel_scale": 1.0})).json()["id"]
        await client.post(f"/api/maps/{map_id}/obstacles", json={"x": 100, "y": 200})
        r = await client.get(f"/api/maps/{map_id}")
        assert r.status_code == 200
        assert len(r.json()["obstacles"]) == 1

    async def test_update_obstacle(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "ObsUpd", "pixel_scale": 1.0})).json()["id"]
        cr = await client.post(f"/api/maps/{map_id}/obstacles", json={"x": 0, "y": 0, "width": 80, "height": 80})
        obs_id = cr.json()["id"]
        r = await client.put(f"/api/maps/{map_id}/obstacles/{obs_id}", json={"x": 500, "y": 600, "width": 120})
        assert r.status_code == 200
        d = r.json()
        assert d["x"] == 500
        assert d["y"] == 600
        assert d["width"] == 120

    async def test_update_obstacle_not_found(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "ObsNF", "pixel_scale": 1.0})).json()["id"]
        r = await client.put(f"/api/maps/{map_id}/obstacles/9999", json={"x": 10})
        assert r.status_code == 404

    async def test_delete_obstacle(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "ObsDel", "pixel_scale": 1.0})).json()["id"]
        cr = await client.post(f"/api/maps/{map_id}/obstacles", json={"x": 0, "y": 0})
        obs_id = cr.json()["id"]
        r = await client.delete(f"/api/maps/{map_id}/obstacles/{obs_id}")
        assert r.status_code == 200
        r = await client.get(f"/api/maps/{map_id}")
        assert len(r.json()["obstacles"]) == 0

    async def test_obstacle_blocks_path(self, client: AsyncClient):
        map_id = (await client.post("/api/maps", json={"name": "ObsBlock", "pixel_scale": 0.01})).json()["id"]
        n1 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 0, "y": 0})).json()["id"]
        n2 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 100, "y": 0})).json()["id"]
        n3 = (await client.post(f"/api/maps/{map_id}/nodes", json={"x": 200, "y": 0})).json()["id"]
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n1, "target_node_id": n2, "length": 100})
        await client.post(f"/api/maps/{map_id}/edges", json={"source_node_id": n2, "target_node_id": n3, "length": 100})
        await client.post(f"/api/maps/{map_id}/obstacles", json={"x": 50, "y": -40, "width": 80, "height": 80})
        r = await client.get(f"/api/plan/shortest-path/{map_id}", params={"start_node_id": n1, "end_node_id": n3})
        assert r.status_code == 400
