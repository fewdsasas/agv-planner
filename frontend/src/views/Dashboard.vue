<template>
  <div class="dashboard">
    <div class="db-toolbar">
      <el-button-group>
        <el-button @click="loadMapList" size="small">
          <el-icon><FolderOpened /></el-icon>
          选择地图
        </el-button>
      </el-button-group>
      <span style="margin-left: 12px; font-size: 13px; color: #666">
        当前地图：{{ mapStore.mapName || '未选择' }}
      </span>
      <span style="margin-left: 16px; display: inline-flex; align-items: center">
        <span style="font-size: 12px; color: #909399; margin-right: 4px">显示线路</span>
        <el-switch v-model="showEdges" size="small" />
      </span>
    </div>

    <div class="db-body">
      <div class="db-canvas">
        <svg width="100%" height="100%" style="background: #fafafa" :viewBox="svgViewBox">
          <defs>
            <marker id="arrow" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
              <path d="M0,0 L8,3 L0,6" fill="#409eff" />
            </marker>
          </defs>
          <g v-for="edge in displayEdges" :key="'e'+edge.id">
            <line
              :x1="getNode(edge.source_node_id)?.x || 0"
              :y1="getNode(edge.source_node_id)?.y || 0"
              :x2="getNode(edge.target_node_id)?.x || 0"
              :y2="getNode(edge.target_node_id)?.y || 0"
              stroke="#909399"
              stroke-width="2"
              marker-end="url(#arrow)"
            />
          </g>
          <g v-for="o in mapStore.obstacles" :key="'o'+o.id">
            <rect
              :x="o.x" :y="o.y"
              :width="o.width" :height="o.height"
              fill="rgba(245,108,108,0.2)"
              stroke="#e6a23c"
              stroke-width="1"
              stroke-dasharray="4,2"
            />
          </g>
          <g v-for="agv in displayAgvs" :key="'a'+agv.id">
            <circle
              :cx="agv.current_x"
              :cy="agv.current_y"
              r="8"
              :fill="agv.status === '运行中' ? '#67c23a' : agv.status === '暂停' ? '#e6a23c' : '#909399'"
              stroke="#fff"
              stroke-width="2"
            />
            <text :x="agv.current_x + 12" :y="agv.current_y + 4" font-size="11" fill="#303133">
              {{ agv.name }}
            </text>
          </g>
          <g v-for="node in mapStore.nodes" :key="'n'+node.id">
            <circle
              :cx="node.x"
              :cy="node.y"
              r="5"
              fill="#dcdfe6"
              stroke="#c0c4cc"
              stroke-width="1"
            />
            <text :x="node.x + 8" :y="node.y + 3" font-size="10" fill="#909399">
              {{ node.name || node.id }}
            </text>
          </g>
        </svg>
      </div>

      <div class="db-sidebar">
        <el-card shadow="never">
          <template #header>AGV 列表</template>
          <el-table :data="agvList" size="small" max-height="300">
            <el-table-column prop="name" label="名称" width="80" />
            <el-table-column label="状态" width="70">
              <template #default="{ row }">
                <el-tag :type="row.status === '运行中' ? 'success' : row.status === '暂停' ? 'warning' : 'info'" size="small">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="battery" label="电量" width="60" />
            <el-table-column label="操作" width="70">
              <template #default="{ row }">
                <el-button v-if="row.status === '运行中'" link type="warning" size="small" @click="pauseAgv(row)">暂停</el-button>
                <el-button v-if="row.status === '暂停'" link type="success" size="small" @click="resumeAgv(row)">恢复</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div style="margin-top: 12px; display: flex; gap: 8px; flex-wrap: wrap">
            <el-button size="small" @click="showAddTaskDialog = true" type="primary">
              下发任务
            </el-button>
            <el-button size="small" @click="dispatchTasks" :disabled="pendingTasks.length === 0">
              批量规划
            </el-button>
            <el-button size="small" @click="simulateAGVs">
              启动模拟
            </el-button>
            <el-button size="small" @click="initAgvs">
              初始化AGV
            </el-button>
          </div>
        </el-card>

        <el-card shadow="never" style="margin-top: 8px">
          <template #header>任务列表</template>
          <el-table :data="taskList" size="small" max-height="200">
            <el-table-column prop="id" label="ID" width="50" />
            <el-table-column prop="agv_id" label="AGV" width="60" />
            <el-table-column label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.status === '已完成' ? 'success' : row.status === '已取消' ? 'danger' : row.status === '执行中' ? 'primary' : 'warning'" size="small">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="路线" width="180">
              <template #default="{ row }">
                <span style="font-size: 12px; color: #666">
                  {{ getNodeName(row.start_node_id) }} → {{ getNodeName(row.end_node_id) }}
                </span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="60">
              <template #default="{ row }">
                <el-button v-if="row.status !== '已完成' && row.status !== '已取消'" link type="danger" size="small" @click="cancelTask(row.id)">取消</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </div>
    </div>

    <el-dialog v-model="showAddTaskDialog" title="下发任务" width="400px">
      <el-form label-position="top" size="small">
        <el-form-item label="选择AGV">
          <el-select v-model="newTaskAgvId" style="width: 100%">
            <el-option v-for="a in agvList" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="起点节点">
          <el-select v-model="newTaskStartId" style="width: 100%">
            <el-option v-for="n in mapStore.nodes" :key="n.id" :label="n.name || `节点${n.id}`" :value="n.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="终点节点">
          <el-select v-model="newTaskEndId" style="width: 100%">
            <el-option v-for="n in mapStore.nodes" :key="n.id" :label="n.name || `节点${n.id}`" :value="n.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddTaskDialog = false">取消</el-button>
        <el-button type="primary" @click="submitTask">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useMapStore } from '@/stores/map'
import { mapApi, planApi, agvApi, taskApi } from '@/api'

const mapStore = useMapStore()

const agvList = ref([])
const taskList = ref([])
const ws = ref(null)
const showAddTaskDialog = ref(false)
const newTaskAgvId = ref(null)
const newTaskStartId = ref(null)
const newTaskEndId = ref(null)

const activeAnimations = ref([])
const showEdges = ref(true)

const displayAgvs = computed(() => agvList.value.filter((a) => a.status !== '空闲'))

const displayEdges = computed(() => showEdges.value ? mapStore.edges : [])

const pendingTasks = computed(() =>
  taskList.value.filter((t) => t.status === '待规划' || t.status === '已规划')
)

const svgViewBox = computed(() => {
  const nodes = mapStore.nodes
  if (!nodes || nodes.length === 0) return '0 0 800 600'
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity
  for (const n of nodes) {
    if (n.x < minX) minX = n.x
    if (n.y < minY) minY = n.y
    if (n.x > maxX) maxX = n.x
    if (n.y > maxY) maxY = n.y
  }
  if (minX === Infinity) return '0 0 800 600'
  const pad = 80
  const w = (maxX - minX) + pad * 2
  const h = (maxY - minY) + pad * 2
  return `${minX - pad} ${minY - pad} ${w} ${h}`
})

function getNode(nodeId) {
  return mapStore.nodes.find((n) => n.id === nodeId)
}

function getNodeName(nodeId) {
  const n = mapStore.nodes.find((n) => n.id === nodeId)
  return n ? n.name || `#${n.id}` : `#${nodeId}`
}

let wsReconnectTimer = null

function connectWebSocket() {
  const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
  const wsUrl = `${protocol}//${location.host}/ws`
  ws.value = new WebSocket(wsUrl)
  ws.value.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      if (data.type === 'agv_position') {
        const idx = agvList.value.findIndex((a) => a.id === data.agv_id)
        if (idx !== -1) {
          agvList.value[idx].current_x = data.x
          agvList.value[idx].current_y = data.y
          agvList.value[idx].status = data.status
        }
      }
    } catch {}
  }
  ws.value.onclose = () => {
    wsReconnectTimer = setTimeout(connectWebSocket, 5000)
  }
}

async function loadMapList() {
  try {
    const res = await mapApi.listMaps()
    if (res.data.length > 0) {
      await mapStore.loadMap(res.data[0].id)
      await loadAgvs()
      await loadTasks()
    }
  } catch {
    ElMessage.error('无法连接后端，请确认后端已启动')
  }
}

async function loadAgvs() {
  try {
    const res = await agvApi.list()
    agvList.value = res.data
  } catch {
    ElMessage.error('加载AGV列表失败')
  }
}

async function loadTasks() {
  try {
    const res = await taskApi.list()
    taskList.value = res.data
  } catch {
    ElMessage.error('加载任务列表失败')
  }
}

async function initAgvs() {
  for (let i = 1; i <= 10; i++) {
    try {
      const res = await agvApi.create({ name: `AGV-${String(i).padStart(2, '0')}`, speed: 1.0 + (i % 3) * 0.5 })
      const agv = res.data
      if (mapStore.nodes.length > 0) {
        const node = mapStore.nodes[i % mapStore.nodes.length]
        await agvApi.update(agv.id, {
          current_node_id: node.id,
          current_x: node.x,
          current_y: node.y,
        })
      }
    } catch {
      break
    }
  }
  await loadAgvs()
  ElMessage.success('已初始化10台AGV')
}

async function simulateAGVs() {
  for (const task of pendingTasks.value) {
    if (task.status !== '已规划') continue
    const agv = agvList.value.find((a) => a.id === task.agv_id)
    if (!agv || agv.status === '运行中') continue

    let pathNodes = []
    try {
      pathNodes = JSON.parse(task.path || '[]')
    } catch {
      continue
    }
    if (pathNodes.length < 2) continue

    agv.status = '运行中'
    task.status = '执行中'
    await taskApi.update(task.id, { status: '执行中' })
    await agvApi.update(agv.id, { status: '运行中' })

    animateAGV(agv, pathNodes, task)
  }
}

function animateAGV(agv, pathNodes, task) {
  if (pathNodes.length < 2) return
  const totalSteps = pathNodes.length * 20
  let step = 0
  const interval = setInterval(() => {
    if (step >= totalSteps) {
      clearInterval(interval)
      const lastNode = getNode(pathNodes[pathNodes.length - 1].node_id)
      if (lastNode) {
        agv.current_x = lastNode.x
        agv.current_y = lastNode.y
      }
      agv.status = '空闲'
      task.status = '已完成'
      agvApi.update(agv.id, { status: '空闲', current_x: agv.current_x, current_y: agv.current_y })
      taskApi.update(task.id, { status: '已完成' })
      return
    }
    const pathIdx = Math.floor(step / 20)
    const frac = (step % 20) / 20
    const fromNode = getNode(pathNodes[pathIdx].node_id)
    const toNode = getNode(pathNodes[Math.min(pathIdx + 1, pathNodes.length - 1)].node_id)
    if (fromNode && toNode) {
      agv.current_x = fromNode.x + (toNode.x - fromNode.x) * frac
      agv.current_y = fromNode.y + (toNode.y - fromNode.y) * frac
    }
    step++
  }, 100)
  activeAnimations.value.push(interval)
}

async function dispatchTasks() {
  if (pendingTasks.value.length === 0) {
    ElMessage.warning('没有待规划的任务')
    return
  }
  const mapId = mapStore.currentMapId
  if (!mapId) {
    ElMessage.warning('请先选择地图')
    return
  }
  try {
    const res = await taskApi.planMulti({
      map_id: mapId,
      task_ids: pendingTasks.value.map((t) => t.id),
    })
    ElMessage.success(`已规划 ${res.data.length} 个任务`)
    await loadTasks()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '规划失败')
  }
}

async function submitTask() {
  if (!newTaskAgvId.value || !newTaskStartId.value || !newTaskEndId.value) {
    ElMessage.warning('请完整填写任务信息')
    return
  }
  try {
    await taskApi.create({
      agv_id: newTaskAgvId.value,
      start_node_id: newTaskStartId.value,
      end_node_id: newTaskEndId.value,
    })
    ElMessage.success('任务已创建')
    showAddTaskDialog.value = false
    newTaskAgvId.value = null
    newTaskStartId.value = null
    newTaskEndId.value = null
    await loadTasks()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '创建失败')
  }
}

async function cancelTask(taskId) {
  try {
    await taskApi.update(taskId, { status: '已取消' })
    await loadTasks()
  } catch (e) {
    ElMessage.error('取消失败')
  }
}

async function pauseAgv(agv) {
  try {
    await agvApi.update(agv.id, { status: '暂停' })
    agv.status = '暂停'
  } catch {
    ElMessage.error('操作失败')
  }
}

async function resumeAgv(agv) {
  try {
    await agvApi.update(agv.id, { status: '空闲' })
    agv.status = '空闲'
  } catch {
    ElMessage.error('操作失败')
  }
}

onMounted(() => {
  loadMapList()
  connectWebSocket()
})

onUnmounted(() => {
  if (wsReconnectTimer) clearTimeout(wsReconnectTimer)
  if (ws.value) ws.value.close()
  activeAnimations.value.forEach(clearInterval)
})
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 50px);
}
.db-toolbar {
  display: flex;
  align-items: center;
  padding: 8px 16px;
  background: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
  flex-shrink: 0;
}
.db-body {
  display: flex;
  flex: 1;
  overflow: hidden;
}
.db-canvas {
  flex: 1;
  position: relative;
}
.db-sidebar {
  width: 360px;
  background: #fff;
  border-left: 1px solid #e4e7ed;
  padding: 8px;
  overflow-y: auto;
  flex-shrink: 0;
}
</style>
