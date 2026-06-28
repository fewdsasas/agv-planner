import { defineStore } from 'pinia'
import { mapApi, obstacleApi } from '@/api'

export const useMapStore = defineStore('map', {
  state: () => ({
    currentMapId: null,
    mapName: '未命名地图',
    pixelScale: 1.0,
    nodes: [],
    edges: [],
    obstacles: [],
    selectedNodeId: null,
    selectedEdgeId: null,
    selectedObstacleId: null,
    mode: 'view',
  }),

  getters: {
    selectedNode: (state) => state.nodes.find((n) => n.id === state.selectedNodeId) || null,
    selectedEdge: (state) => state.edges.find((e) => e.id === state.selectedEdgeId) || null,
    selectedObstacle: (state) => state.obstacles.find((o) => o.id === state.selectedObstacleId) || null,
    nodeMap: (state) => {
      const map = {}
      for (const n of state.nodes) {
        map[n.id] = n
      }
      return map
    },
  },

  actions: {
    async loadMap(mapId) {
      const res = await mapApi.getMap(mapId)
      const data = res.data
      this.currentMapId = data.id
      this.mapName = data.name
      this.pixelScale = data.pixel_scale
      this.nodes = data.nodes || []
      this.edges = data.edges || []
      this.obstacles = data.obstacles || []
      this.selectedNodeId = null
      this.selectedEdgeId = null
      this.selectedObstacleId = null
    },

    async createMap(name) {
      const res = await mapApi.createMap({ name })
      const data = res.data
      this.currentMapId = data.id
      this.mapName = data.name
      this.pixelScale = data.pixel_scale
      this.nodes = []
      this.edges = []
      this.obstacles = []
      return data
    },

    async addNode(x, y, name = '', nodeType = '普通') {
      if (!this.currentMapId) throw new Error('请先创建或打开一个地图')
      const res = await mapApi.addNode(this.currentMapId, { x, y, name, node_type: nodeType })
      this.nodes.push(res.data)
      return res.data
    },

    async updateNode(nodeId, data) {
      if (!this.currentMapId) return
      const res = await mapApi.updateNode(this.currentMapId, nodeId, data)
      const idx = this.nodes.findIndex((n) => n.id === nodeId)
      if (idx !== -1) this.nodes[idx] = res.data
    },

    async deleteNode(nodeId) {
      if (!this.currentMapId) return
      await mapApi.deleteNode(this.currentMapId, nodeId)
      this.nodes = this.nodes.filter((n) => n.id !== nodeId)
      this.edges = this.edges.filter((e) => e.source_node_id !== nodeId && e.target_node_id !== nodeId)
      if (this.selectedNodeId === nodeId) this.selectedNodeId = null
    },

    async addEdge(sourceNodeId, targetNodeId) {
      if (!this.currentMapId) return
      const exists = this.edges.some(
        (e) => e.source_node_id === sourceNodeId && e.target_node_id === targetNodeId
      )
      if (exists) return
      const sn = this.nodes.find((n) => n.id === sourceNodeId)
      const tn = this.nodes.find((n) => n.id === targetNodeId)
      const length = sn && tn
        ? Math.round(Math.sqrt((sn.x - tn.x) ** 2 + (sn.y - tn.y) ** 2) * (this.pixelScale / 100) * 100) / 100
        : 0
      const res = await mapApi.addEdge(this.currentMapId, {
        source_node_id: sourceNodeId,
        target_node_id: targetNodeId,
        length: length,
        direction: '双向',
      })
      this.edges.push(res.data)
    },

    async updateEdge(edgeId, data) {
      if (!this.currentMapId) return
      const res = await mapApi.updateEdge(this.currentMapId, edgeId, data)
      const idx = this.edges.findIndex((e) => e.id === edgeId)
      if (idx !== -1) this.edges[idx] = res.data
    },

    async deleteEdge(edgeId) {
      if (!this.currentMapId) return
      await mapApi.deleteEdge(this.currentMapId, edgeId)
      this.edges = this.edges.filter((e) => e.id !== edgeId)
      if (this.selectedEdgeId === edgeId) this.selectedEdgeId = null
    },

    setMode(mode) {
      this.mode = mode
    },

    selectNode(nodeId) {
      this.selectedNodeId = nodeId
      this.selectedEdgeId = null
    },

    selectEdge(edgeId) {
      this.selectedEdgeId = edgeId
      this.selectedNodeId = null
    },

    clearSelection() {
      this.selectedNodeId = null
      this.selectedEdgeId = null
      this.selectedObstacleId = null
    },

    selectObstacle(obstacleId) {
      this.selectedObstacleId = obstacleId
      this.selectedNodeId = null
      this.selectedEdgeId = null
    },

    async addObstacle(x, y, width = 80, height = 80) {
      if (!this.currentMapId) return
      const res = await obstacleApi.create(this.currentMapId, { x, y, width, height })
      this.obstacles.push(res.data)
      return res.data
    },

    async updateObstacle(obstacleId, data) {
      if (!this.currentMapId) return
      const res = await obstacleApi.update(this.currentMapId, obstacleId, data)
      const idx = this.obstacles.findIndex((o) => o.id === obstacleId)
      if (idx !== -1) this.obstacles[idx] = res.data
    },

    async deleteObstacle(obstacleId) {
      if (!this.currentMapId) return
      await obstacleApi.delete(this.currentMapId, obstacleId)
      this.obstacles = this.obstacles.filter((o) => o.id !== obstacleId)
      if (this.selectedObstacleId === obstacleId) this.selectedObstacleId = null
    },
  },
})
