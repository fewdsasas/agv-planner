import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

export const mapApi = {
  listMaps: () => api.get('/maps'),
  getMap: (id) => api.get(`/maps/${id}`),
  createMap: (data) => api.post('/maps', data),
  updateMap: (id, data) => api.put(`/maps/${id}`, data),
  deleteMap: (id) => api.delete(`/maps/${id}`),
  addNode: (mapId, data) => api.post(`/maps/${mapId}/nodes`, data),
  updateNode: (mapId, nodeId, data) => api.put(`/maps/${mapId}/nodes/${nodeId}`, data),
  deleteNode: (mapId, nodeId) => api.delete(`/maps/${mapId}/nodes/${nodeId}`),
  addEdge: (mapId, data) => api.post(`/maps/${mapId}/edges`, data),
  updateEdge: (mapId, edgeId, data) => api.put(`/maps/${mapId}/edges/${edgeId}`, data),
  deleteEdge: (mapId, edgeId) => api.delete(`/maps/${mapId}/edges/${edgeId}`),
  exportMap: (mapId) => api.post(`/maps/${mapId}/export`),
}

export const planApi = {
  shortestPath: (mapId, startNodeId, endNodeId) =>
    api.get(`/plan/shortest-path/${mapId}`, {
      params: { start_node_id: startNodeId, end_node_id: endNodeId },
    }),
}

export const agvApi = {
  list: () => api.get('/agvs'),
  get: (id) => api.get(`/agvs/${id}`),
  create: (data) => api.post('/agvs', data),
  update: (id, data) => api.put(`/agvs/${id}`, data),
  delete: (id) => api.delete(`/agvs/${id}`),
}

export const taskApi = {
  list: () => api.get('/tasks'),
  get: (id) => api.get(`/tasks/${id}`),
  create: (data) => api.post('/tasks', data),
  update: (id, data) => api.put(`/tasks/${id}`, data),
  delete: (id) => api.delete(`/tasks/${id}`),
  planMulti: (data) => api.post('/tasks/plan-multi', data),
}

export const obstacleApi = {
  create: (mapId, data) => api.post(`/maps/${mapId}/obstacles`, data),
  update: (mapId, id, data) => api.put(`/maps/${mapId}/obstacles/${id}`, data),
  delete: (mapId, id) => api.delete(`/maps/${mapId}/obstacles/${id}`),
}

export default api
