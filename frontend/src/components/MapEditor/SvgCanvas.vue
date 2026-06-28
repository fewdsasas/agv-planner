<template>
  <div
    ref="containerRef"
    class="svg-container"
    @contextmenu.prevent
  >
    <svg
      ref="svgRef"
      :width="viewBoxWidth"
      :height="viewBoxHeight"
      :viewBox="`${viewBox.x} ${viewBox.y} ${viewBox.w} ${viewBox.h}`"
      style="cursor: cursorStyle"
    >
      <defs>
        <marker
          id="arrowhead"
          markerWidth="10"
          markerHeight="7"
          refX="10"
          refY="3.5"
          orient="auto"
        >
          <polygon points="0 0, 10 3.5, 0 7" fill="#909399" />
        </marker>
        <marker
          id="arrowhead-selected"
          markerWidth="10"
          markerHeight="7"
          refX="10"
          refY="3.5"
          orient="auto"
        >
          <polygon points="0 0, 10 3.5, 0 7" fill="#409eff" />
        </marker>
      </defs>

      <rect
        x="0" y="0"
        :width="viewBox.w"
        :height="viewBox.h"
        fill="#fafafa"
        @mousedown="onCanvasMouseDown"
        @mousemove="onCanvasMouseMove"
        @mouseup="onCanvasMouseUp"
        @click="onCanvasClick"
      />

      <g v-for="edge in edges" :key="'e' + edge.id">
        <line
          :x1="getNodeX(edge.source_node_id)"
          :y1="getNodeY(edge.source_node_id)"
          :x2="getNodeX(edge.target_node_id)"
          :y2="getNodeY(edge.target_node_id)"
          :stroke="edge.id === selectedEdgeId ? '#409eff' : '#909399'"
          :stroke-width="edge.id === selectedEdgeId ? 3 : 2"
          marker-end="url(#arrowhead)"
          class="edge-line"
          @click.stop="onEdgeClick(edge.id)"
        />
        <text
          :x="(getNodeX(edge.source_node_id) + getNodeX(edge.target_node_id)) / 2"
          :y="(getNodeY(edge.source_node_id) + getNodeY(edge.target_node_id)) / 2 - 6"
          text-anchor="middle"
          font-size="10"
          fill="#909399"
          pointer-events="none"
        >
          {{ edge.length.toFixed(0) }}
        </text>
      </g>

      <line
        v-if="tempEdge"
        :x1="tempEdge.x1"
        :y1="tempEdge.y1"
        :x2="tempEdge.x2"
        :y2="tempEdge.y2"
        stroke="#409eff"
        stroke-width="2"
        stroke-dasharray="5,3"
        marker-end="url(#arrowhead)"
      />

      <g v-for="node in nodes" :key="'n' + node.id">
        <circle
          :cx="node.x"
          :cy="node.y"
          :r="node.id === selectedNodeId ? 10 : 8"
          :fill="nodeColor(node)"
          :stroke="node.id === selectedNodeId ? '#409eff' : '#606266'"
          :stroke-width="node.id === selectedNodeId ? 3 : 1.5"
          class="node-circle"
          @mousedown.stop="onNodeMouseDown($event, node)"
          @click.stop="onNodeClick(node.id)"
        />
        <text
          :x="node.x"
          :y="node.y - 14"
          text-anchor="middle"
          font-size="11"
          fill="#303133"
          pointer-events="none"
        >
          {{ node.name || `#${node.id}` }}
        </text>
      </g>

      <g v-for="o in obstacles" :key="'o' + o.id">
        <rect
          :x="o.x"
          :y="o.y"
          :width="o.width"
          :height="o.height"
          :fill="o.id === selectedObstacleId ? 'rgba(245,108,108,0.4)' : 'rgba(245,108,108,0.25)'"
          :stroke="o.id === selectedObstacleId ? '#f56c6c' : '#e6a23c'"
          :stroke-width="o.id === selectedObstacleId ? 3 : 1.5"
          stroke-dasharray="4,2"
          class="obstacle-rect"
          @click.stop="onObstacleClick(o.id)"
        />
      </g>
    </svg>

    <div class="zoom-controls">
      <el-button size="small" @click="zoomIn" :icon="Plus" circle />
      <el-button size="small" @click="zoomOut" :icon="Minus" circle />
      <el-button size="small" @click="resetView" :icon="FullScreen" circle />
    </div>

    <div class="coord-display" v-if="mouseCoords">
      ({{ mouseCoords.x.toFixed(0) }}, {{ mouseCoords.y.toFixed(0) }})
    </div>

    <div class="mode-hint" v-if="mode === 'addNode'">
      点击画布添加节点
    </div>
    <div class="mode-hint" v-if="mode === 'addEdge'">
      点击起点节点，再点击终点节点创建路径
    </div>
    <div class="mode-hint" v-if="mode === 'addObstacle'">
      点击画布添加障碍物
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { Plus, Minus, FullScreen } from '@element-plus/icons-vue'

const props = defineProps({
  mode: { type: String, default: 'select' },
  nodes: { type: Array, default: () => [] },
  edges: { type: Array, default: () => [] },
  obstacles: { type: Array, default: () => [] },
  selectedNodeId: { type: Number, default: null },
  selectedEdgeId: { type: Number, default: null },
  selectedObstacleId: { type: Number, default: null },
  nodeMap: { type: Object, default: () => ({}) },
})

const emit = defineEmits([
  'addNode', 'selectNode', 'updateNode',
  'addEdge', 'selectEdge', 'clearSelection', 'canvasClick',
  'addObstacle', 'selectObstacle',
])

const containerRef = ref(null)
const svgRef = ref(null)
const mouseCoords = ref(null)
const tempEdge = ref(null)
const edgeSourceId = ref(null)

const viewBox = ref({ x: 0, y: 0, w: 1200, h: 800 })
const viewBoxWidth = ref(1200)
const viewBoxHeight = ref(800)
const zoomLevel = ref(1)
const panning = ref(false)
const panStart = ref({ x: 0, y: 0 })
const dragging = ref(null)
const pendingDragNode = ref(null)
let mouseMoved = false

const cursorStyle = computed(() => {
  if (props.mode === 'addNode') return 'crosshair'
  if (props.mode === 'addEdge') return 'pointer'
  if (props.mode === 'addObstacle') return 'crosshair'
  return 'default'
})

function getNodeX(nodeId) {
  const n = props.nodes.find((n) => n.id === nodeId)
  return n ? n.x : 0
}

function getNodeY(nodeId) {
  const n = props.nodes.find((n) => n.id === nodeId)
  return n ? n.y : 0
}

function nodeColor(node) {
  switch (node.node_type) {
    case '充电点': return '#e6a23c'
    case '装卸点': return '#67c23a'
    case '路口': return '#909399'
    default: return '#409eff'
  }
}

function screenToSvg(sx, sy) {
  const rect = svgRef.value?.getBoundingClientRect()
  if (!rect) return { x: 0, y: 0 }
  const scaleX = viewBox.value.w / rect.width
  const scaleY = viewBox.value.h / rect.height
  return {
    x: (sx - rect.left) * scaleX + viewBox.value.x,
    y: (sy - rect.top) * scaleY + viewBox.value.y,
  }
}

function onCanvasMouseDown(e) {
  if (e.button === 0) {
    mouseMoved = false
    panStart.value = { x: e.clientX, y: e.clientY }
  }
}

function onCanvasMouseMove(e) {
  const pos = screenToSvg(e.clientX, e.clientY)
  mouseCoords.value = { x: pos.x, y: pos.y }

  if (panning.value) {
    const dx = e.clientX - panStart.value.x
    const dy = e.clientY - panStart.value.y
    const scaleX = viewBox.value.w / containerRef.value?.clientWidth
    const scaleY = viewBox.value.h / containerRef.value?.clientHeight
    viewBox.value.x -= dx * scaleX
    viewBox.value.y -= dy * scaleY
    panStart.value = { x: e.clientX, y: e.clientY }
    return
  }

  if (e.buttons === 1 && !mouseMoved) {
    const dx = e.clientX - panStart.value.x
    const dy = e.clientY - panStart.value.y
    if (Math.abs(dx) > 3 || Math.abs(dy) > 3) {
      mouseMoved = true
      panning.value = true
    }
  }

  if (e.buttons === 1 && pendingDragNode.value && !mouseMoved) {
    const dx = e.clientX - pendingDragNode.value.startX
    const dy = e.clientY - pendingDragNode.value.startY
    if (Math.abs(dx) > 3 || Math.abs(dy) > 3) {
      mouseMoved = true
      dragging.value = pendingDragNode.value.node
      pendingDragNode.value = null
    }
    return
  }

  if (dragging.value) {
    const node = dragging.value
    const newX = Math.round(pos.x)
    const newY = Math.round(pos.y)
    if (newX !== node.x || newY !== node.y) {
      emit('updateNode', node.id, newX, newY)
    }
    return
  }

  if (tempEdge.value) {
    tempEdge.value.x2 = pos.x
    tempEdge.value.y2 = pos.y
  }
}

function onCanvasMouseUp() {
  if (panning.value) {
    panning.value = false
  }
  if (dragging.value) {
    dragging.value = null
  }
  pendingDragNode.value = null
}

function onObstacleClick(obstacleId) {
  emit('selectObstacle', obstacleId)
}

function onCanvasClick(e) {
  if (props.mode === 'addNode' && !mouseMoved) {
    const pos = screenToSvg(e.clientX, e.clientY)
    emit('addNode', Math.round(pos.x), Math.round(pos.y))
    emit('canvasClick')
  }
  if (props.mode === 'addObstacle' && !mouseMoved) {
    const pos = screenToSvg(e.clientX, e.clientY)
    emit('addObstacle', Math.round(pos.x), Math.round(pos.y))
    emit('canvasClick')
  }
}

function onNodeMouseDown(e, node) {
  if (props.mode === 'select') {
    mouseMoved = false
    pendingDragNode.value = { node, startX: e.clientX, startY: e.clientY }
    emit('selectNode', node.id)
  }
}

function onNodeClick(nodeId) {
  if (props.mode === 'addEdge') {
    if (edgeSourceId.value === null) {
      edgeSourceId.value = nodeId
      const n = props.nodes.find((n) => n.id === nodeId)
      if (n) {
        tempEdge.value = { x1: n.x, y1: n.y, x2: n.x, y2: n.y }
      }
    } else if (edgeSourceId.value !== nodeId) {
      emit('addEdge', edgeSourceId.value, nodeId)
      edgeSourceId.value = null
      tempEdge.value = null
    } else {
      edgeSourceId.value = null
      tempEdge.value = null
    }
  } else if (props.mode === 'select') {
    emit('selectNode', nodeId)
  }
}

function onEdgeClick(edgeId) {
  if (props.mode === 'select') {
    emit('selectEdge', edgeId)
  }
}

function zoomIn() {
  zoomLevel.value *= 1.2
  const cx = viewBox.value.x + viewBox.value.w / 2
  const cy = viewBox.value.y + viewBox.value.h / 2
  viewBox.value.w /= 1.2
  viewBox.value.h /= 1.2
  viewBox.value.x = cx - viewBox.value.w / 2
  viewBox.value.y = cy - viewBox.value.h / 2
}

function zoomOut() {
  zoomLevel.value /= 1.2
  const cx = viewBox.value.x + viewBox.value.w / 2
  const cy = viewBox.value.y + viewBox.value.h / 2
  viewBox.value.w *= 1.2
  viewBox.value.h *= 1.2
  viewBox.value.x = cx - viewBox.value.w / 2
  viewBox.value.y = cy - viewBox.value.h / 2
}

function resetView() {
  if (props.nodes.length === 0) {
    viewBox.value = { x: 0, y: 0, w: 1200, h: 800 }
  } else {
    const xs = props.nodes.map((n) => n.x)
    const ys = props.nodes.map((n) => n.y)
    const minX = Math.min(...xs) - 100
    const maxX = Math.max(...xs) + 100
    const minY = Math.min(...ys) - 100
    const maxY = Math.max(...ys) + 100
    viewBox.value = {
      x: minX,
      y: minY,
      w: Math.max(maxX - minX, 400),
      h: Math.max(maxY - minY, 300),
    }
  }
  zoomLevel.value = 1
}

watch(() => props.nodes.length, () => {
  if (props.nodes.length > 0 && zoomLevel.value === 1) {
    resetView()
  }
})

function updateViewBoxSize() {
  if (containerRef.value) {
    viewBoxWidth.value = containerRef.value.clientWidth
    viewBoxHeight.value = containerRef.value.clientHeight
  }
}

onMounted(() => {
  updateViewBoxSize()
  window.addEventListener('resize', updateViewBoxSize)
})

onUnmounted(() => {
  window.removeEventListener('resize', updateViewBoxSize)
})
</script>

<style scoped>
.svg-container {
  width: 100%;
  height: 100%;
  position: relative;
  overflow: hidden;
}
.node-circle {
  transition: r 0.15s;
  cursor: pointer;
}
.node-circle:hover {
  r: 10;
}
.edge-line {
  cursor: pointer;
}
.edge-line:hover {
  stroke: #409eff;
  stroke-width: 3;
}
.obstacle-rect {
  cursor: default;
}
.zoom-controls {
  position: absolute;
  bottom: 16px;
  right: 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.coord-display {
  position: absolute;
  bottom: 16px;
  left: 16px;
  font-size: 12px;
  color: #909399;
  background: rgba(255,255,255,0.9);
  padding: 2px 8px;
  border-radius: 4px;
}
.mode-hint {
  position: absolute;
  top: 12px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 13px;
  color: #409eff;
  background: rgba(255,255,255,0.9);
  padding: 4px 16px;
  border-radius: 4px;
  border: 1px solid #409eff;
  pointer-events: none;
}
</style>
