<template>
  <div class="map-editor">
    <div class="toolbar">
      <el-button-group>
        <el-button
          :type="mode === 'select' ? 'primary' : ''"
          @click="setMode('select')"
          size="small"
        >
          <el-icon><Select /></el-icon>
          选择
        </el-button>
        <el-button
          :type="mode === 'addNode' ? 'primary' : ''"
          @click="setMode('addNode')"
          size="small"
        >
          <el-icon><Plus /></el-icon>
          添加节点
        </el-button>
        <el-button
          :type="mode === 'addEdge' ? 'primary' : ''"
          @click="setMode('addEdge')"
          size="small"
        >
          <el-icon><Link /></el-icon>
          连接路径
        </el-button>
        <el-button
          :type="mode === 'addObstacle' ? 'primary' : ''"
          @click="setMode('addObstacle')"
          size="small"
        >
          <el-icon><WarningFilled /></el-icon>
          放置障碍物
        </el-button>
      </el-button-group>

      <el-divider direction="vertical" />

      <el-button @click="handleSaveMap" size="small" type="success">
        <el-icon><Check /></el-icon>
        保存
      </el-button>
      <el-button @click="handleExportMap" size="small">
        <el-icon><Download /></el-icon>
        导出
      </el-button>
      <el-button @click="handleImportMap" size="small">
        <el-icon><Upload /></el-icon>
        导入
      </el-button>

      <el-divider direction="vertical" />

      <span style="font-size:13px;color:#606266;margin:0 8px">
        {{ mapStore.currentMapId ? mapStore.mapName : '未选择地图' }}
      </span>

      <el-button @click="dialogMapListVisible = true" size="small">
        <el-icon><FolderOpened /></el-icon>
        地图列表
      </el-button>
    </div>

    <div class="editor-body">
      <div class="canvas-area">
        <SvgCanvas
          ref="svgCanvas"
          :mode="mode"
          :nodes="mapStore.nodes"
          :edges="mapStore.edges"
          :selectedNodeId="mapStore.selectedNodeId"
          :selectedEdgeId="mapStore.selectedEdgeId"
          :selectedObstacleId="mapStore.selectedObstacleId"
          :obstacles="mapStore.obstacles"
          :nodeMap="mapStore.nodeMap"
          @add-node="handleAddNode"
          @select-node="mapStore.selectNode"
          @update-node="handleUpdateNode"
          @add-edge="handleAddEdge"
          @select-edge="mapStore.selectEdge"
          @select-obstacle="mapStore.selectObstacle"
          @add-obstacle="handleAddObstacle"
          @clear-selection="mapStore.clearSelection"
          @canvas-click="handleCanvasClick"
        />
      </div>

      <div class="property-panel" v-if="mapStore.selectedNode || mapStore.selectedEdge || mapStore.selectedObstacle">
        <div class="panel-title">属性</div>

        <template v-if="mapStore.selectedNode">
          <el-form label-position="top" size="small">
            <el-form-item label="节点ID">
              <el-input :model-value="mapStore.selectedNode.id" disabled />
            </el-form-item>
            <el-form-item label="名称">
              <el-input v-model="editForm.name" @change="updateNodeProp()" />
            </el-form-item>
            <el-form-item label="X">
              <el-input-number v-model="editForm.x" @change="updateNodeProp()" :step="10" />
            </el-form-item>
            <el-form-item label="Y">
              <el-input-number v-model="editForm.y" @change="updateNodeProp()" :step="10" />
            </el-form-item>
            <el-form-item label="类型">
              <el-select v-model="editForm.node_type" @change="updateNodeProp()">
                <el-option label="普通" value="普通" />
                <el-option label="路口" value="路口" />
                <el-option label="充电点" value="充电点" />
                <el-option label="装卸点" value="装卸点" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="danger" @click="handleDeleteNode" size="small">
                删除节点
              </el-button>
            </el-form-item>
          </el-form>
        </template>

        <template v-if="mapStore.selectedEdge">
          <el-form label-position="top" size="small">
            <el-form-item label="边ID">
              <el-input :model-value="mapStore.selectedEdge.id" disabled />
            </el-form-item>
            <el-form-item label="起点">
              <el-input :model-value="getNodeName(mapStore.selectedEdge.source_node_id)" disabled />
            </el-form-item>
            <el-form-item label="终点">
              <el-input :model-value="getNodeName(mapStore.selectedEdge.target_node_id)" disabled />
            </el-form-item>
            <el-form-item label="方向">
              <el-select v-model="edgeForm.direction" @change="updateEdgeProp()">
                <el-option label="双向" value="双向" />
                <el-option label="正向" value="正向" />
                <el-option label="反向" value="反向" />
              </el-select>
            </el-form-item>
            <el-form-item label="限速 (m/s)">
              <el-input-number v-model="edgeForm.max_speed" @change="updateEdgeProp()" :step="0.5" :min="0.1" />
            </el-form-item>
            <el-form-item>
              <el-button type="danger" @click="handleDeleteEdge" size="small">
                删除边
              </el-button>
            </el-form-item>
          </el-form>
        </template>

        <template v-if="mapStore.selectedObstacle">
          <el-form label-position="top" size="small">
            <el-form-item label="障碍物ID">
              <el-input :model-value="mapStore.selectedObstacle.id" disabled />
            </el-form-item>
            <el-form-item label="X">
              <el-input-number v-model="obstacleForm.x" @change="updateObstacleProp()" :step="10" />
            </el-form-item>
            <el-form-item label="Y">
              <el-input-number v-model="obstacleForm.y" @change="updateObstacleProp()" :step="10" />
            </el-form-item>
            <el-form-item label="宽度">
              <el-input-number v-model="obstacleForm.width" @change="updateObstacleProp()" :min="20" :step="10" />
            </el-form-item>
            <el-form-item label="高度">
              <el-input-number v-model="obstacleForm.height" @change="updateObstacleProp()" :min="20" :step="10" />
            </el-form-item>
            <el-form-item>
              <el-button type="danger" @click="handleDeleteObstacle" size="small">
                删除障碍物
              </el-button>
            </el-form-item>
          </el-form>
        </template>
      </div>
    </div>

    <el-dialog v-model="dialogMapListVisible" title="地图列表" width="500px">
      <el-table :data="mapList" style="width: 100%" @row-dblclick="handleSelectMap">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="updated_at" label="更新时间" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleSelectMap(row)">打开</el-button>
            <el-button type="danger" link @click="handleDeleteMap(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 12px">
        <el-input v-model="newMapName" placeholder="输入新地图名称" style="width: 200px" />
        <el-button @click="handleCreateMap" type="primary" style="margin-left: 8px">新建地图</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useMapStore } from '@/stores/map'
import { mapApi, obstacleApi } from '@/api'
import SvgCanvas from '@/components/MapEditor/SvgCanvas.vue'

const mapStore = useMapStore()
const svgCanvas = ref(null)

const mode = ref('select')
const dialogMapListVisible = ref(false)
const mapList = ref([])
const newMapName = ref('')

const editForm = ref({ name: '', x: 0, y: 0, node_type: '普通' })
const edgeForm = ref({ direction: '双向', max_speed: 1.0 })
const obstacleForm = ref({ x: 0, y: 0, width: 80, height: 80 })

function setMode(m) {
  mode.value = m
}

watch(() => mapStore.selectedNode, (node) => {
  if (node) {
    editForm.value = { name: node.name, x: node.x, y: node.y, node_type: node.node_type }
  }
}, { deep: true })

watch(() => mapStore.selectedEdge, (edge) => {
  if (edge) {
    edgeForm.value = { direction: edge.direction, max_speed: edge.max_speed }
  }
}, { deep: true })

watch(() => mapStore.selectedObstacle, (obs) => {
  if (obs) {
    obstacleForm.value = { x: obs.x, y: obs.y, width: obs.width, height: obs.height }
  }
}, { deep: true })

async function handleAddNode(x, y) {
  try {
    const node = await mapStore.addNode(x, y)
    ElMessage.success(`节点 #${node.id} 已添加`)
  } catch (e) {
    ElMessage.warning(e.message || '添加失败')
  }
}

async function handleUpdateNode(nodeId, x, y) {
  try { await mapStore.updateNode(nodeId, { x, y }) }
  catch (e) { ElMessage.error(e?.response?.data?.detail || e.message || '更新失败') }
}

async function updateNodeProp() {
  if (!mapStore.selectedNode) return
  try { await mapStore.updateNode(mapStore.selectedNode.id, editForm.value) }
  catch (e) { ElMessage.error(e?.response?.data?.detail || e.message || '更新失败') }
}

async function handleDeleteNode() {
  if (!mapStore.selectedNode) return
  try {
    await ElMessageBox.confirm('确定删除此节点？关联的边也会被删除。')
    await mapStore.deleteNode(mapStore.selectedNode.id)
    ElMessage.success('节点已删除')
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e?.response?.data?.detail || e.message || '删除失败')
  }
}

async function handleAddEdge(sourceId, targetId) {
  try { await mapStore.addEdge(sourceId, targetId) }
  catch (e) { ElMessage.error(e?.response?.data?.detail || e.message || '添加边失败') }
}

async function updateEdgeProp() {
  if (!mapStore.selectedEdge) return
  try { await mapStore.updateEdge(mapStore.selectedEdge.id, edgeForm.value) }
  catch (e) { ElMessage.error(e?.response?.data?.detail || e.message || '更新失败') }
}

async function handleDeleteEdge() {
  if (!mapStore.selectedEdge) return
  try {
    await mapStore.deleteEdge(mapStore.selectedEdge.id)
    ElMessage.success('边已删除')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || e.message || '删除失败')
  }
}

function handleCanvasClick() {
  if (mode.value === 'addObstacle') {
    mode.value = 'select'
  }
}

function handleSvgKeydown(e) {
  if (e.key === 'Escape') {
    mode.value = 'select'
    mapStore.clearSelection()
    return
  }
  const tag = e.target?.tagName?.toLowerCase()
  if (tag === 'input' || tag === 'textarea' || tag === 'select' || e.target?.isContentEditable) return

  const step = e.shiftKey ? 50 : 10
  const dir = {
    ArrowUp: { x: 0, y: -step },
    ArrowDown: { x: 0, y: step },
    ArrowLeft: { x: -step, y: 0 },
    ArrowRight: { x: step, y: 0 },
  }[e.key]
  if (!dir) return
  e.preventDefault()

  const node = mapStore.selectedNode
  if (node) {
    mapStore.updateNode(node.id, { x: node.x + dir.x, y: node.y + dir.y })
    return
  }

  const obs = mapStore.selectedObstacle
  if (obs) {
    mapStore.updateObstacle(obs.id, { x: obs.x + dir.x, y: obs.y + dir.y })
  }
}

function getNodeName(nodeId) {
  const n = mapStore.nodes.find((n) => n.id === nodeId)
  return n ? `${n.name || `节点${n.id}`} (${n.id})` : `#${nodeId}`
}

async function withError(fn, msg) {
  try {
    await fn()
  } catch (e) {
    const text = e?.response?.data?.detail || e.message || msg
    ElMessage.error(text)
    throw e
  }
}

async function handleSaveMap() {
  try {
    if (!mapStore.currentMapId) {
      await mapStore.createMap(mapStore.mapName || '未命名地图')
    }
    await mapApi.updateMap(mapStore.currentMapId, { name: mapStore.mapName })
    ElMessage.success('地图已保存')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || e.message || '保存失败')
  }
}

async function handleExportMap() {
  if (!mapStore.currentMapId) {
    ElMessage.warning('请先创建或打开一个地图')
    return
  }
  try {
    const res = await mapApi.exportMap(mapStore.currentMapId)
    const blob = new Blob([JSON.stringify(res.data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${mapStore.mapName || 'map'}.json`
    a.click()
    URL.revokeObjectURL(url)
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || e.message || '导出失败')
  }
}

function handleImportMap() {
  const input = document.createElement('input')
  input.type = 'file'
  input.accept = '.json'
  input.onchange = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    const text = await file.text()
    try {
      const data = JSON.parse(text)
      const res = await mapApi.createMap({ name: data.name || '导入地图', pixel_scale: data.pixel_scale || 1.0 })
      const mapId = res.data.id
      for (const n of data.nodes || []) {
        await mapApi.addNode(mapId, { name: n.name, x: n.x, y: n.y, node_type: n.node_type })
      }
      const nodesRes = await mapApi.getMap(mapId)
      const nodeMap = {}
      for (let i = 0; i < (data.nodes || []).length; i++) {
        nodeMap[i] = nodesRes.data.nodes[i]?.id
      }
      for (const e of data.edges || []) {
        await mapApi.addEdge(mapId, {
          source_node_id: nodeMap[data.nodes.findIndex((n) => n.id === e.source_node_id)],
          target_node_id: nodeMap[data.nodes.findIndex((n) => n.id === e.target_node_id)],
          length: e.length || 0,
          max_speed: e.max_speed || 1.0,
          direction: e.direction || '双向',
        })
      }
      for (const o of data.obstacles || []) {
        await obstacleApi.create(mapId, { x: o.x, y: o.y, width: o.width, height: o.height })
      }
      await mapStore.loadMap(mapId)
      ElMessage.success('地图导入成功')
    } catch {
      ElMessage.error('导入失败，文件格式错误')
    }
  }
  input.click()
}

async function loadMapList() {
  try {
    const res = await mapApi.listMaps()
    mapList.value = res.data
    if (res.data.length === 0) {
      ElMessage.info('暂无地图，点击"新建地图"创建一个')
    }
  } catch {
    ElMessage.error('无法连接后端服务，请确保后端已启动 (python -m uvicorn app.main:app --reload)')
  }
}

async function handleSelectMap(mapItem) {
  try {
    const id = typeof mapItem === 'object' ? mapItem.id : mapItem
    await mapStore.loadMap(id)
    dialogMapListVisible.value = false
    ElMessage.success(`已加载地图 #${id}`)
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || e.message || '加载失败')
  }
}

async function handleCreateMap() {
  try {
    const name = newMapName.value.trim() || '未命名地图'
    await mapStore.createMap(name)
    newMapName.value = ''
    dialogMapListVisible.value = false
    ElMessage.success(`已创建地图: ${name}`)
  } catch (e) {
    const text = e?.response?.data?.detail || e.message || '创建失败'
    ElMessage.error(text)
  }
}

async function handleDeleteMap(mapId) {
  try {
    await ElMessageBox.confirm('确定删除此地图？')
    await mapApi.deleteMap(mapId)
    await loadMapList()
    ElMessage.success('地图已删除')
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e?.response?.data?.detail || e.message || '删除失败')
    }
  }
}

async function handleAddObstacle(x, y) {
  try {
    await mapStore.addObstacle(x, y)
    ElMessage.success('障碍物已添加')
  } catch (e) {
    ElMessage.warning(e?.response?.data?.detail || e.message || '添加失败')
  }
}

async function updateObstacleProp() {
  if (!mapStore.selectedObstacle) return
  try { await mapStore.updateObstacle(mapStore.selectedObstacle.id, obstacleForm.value) }
  catch (e) { ElMessage.error(e?.response?.data?.detail || e.message || '更新失败') }
}

async function handleDeleteObstacle() {
  if (!mapStore.selectedObstacle) return
  try {
    await mapStore.deleteObstacle(mapStore.selectedObstacle.id)
    ElMessage.success('障碍物已删除')
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || e.message || '删除失败')
  }
}

onMounted(() => {
  loadMapList()
  document.addEventListener('keydown', handleSvgKeydown)
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleSvgKeydown)
})
</script>

<style scoped>
.map-editor {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 50px);
}
.toolbar {
  display: flex;
  align-items: center;
  padding: 8px 16px;
  background: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
  gap: 4px;
  flex-shrink: 0;
}
.editor-body {
  display: flex;
  flex: 1;
  overflow: hidden;
}
.canvas-area {
  flex: 1;
  position: relative;
  background: #fafafa;
}
.property-panel {
  width: 280px;
  background: #fff;
  border-left: 1px solid #e4e7ed;
  padding: 12px;
  overflow-y: auto;
  flex-shrink: 0;
}
.panel-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
}
</style>
