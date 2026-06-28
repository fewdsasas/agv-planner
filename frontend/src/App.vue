<template>
  <el-container style="height: 100vh">
    <el-header class="app-header">
      <div class="header-left">
        <span class="app-title">AGV 路径规划系统</span>
      </div>
      <div class="header-right">
        <el-menu
          :default-active="route.path"
          mode="horizontal"
          router
          class="header-menu"
        >
          <el-menu-item index="/map-editor">
            <el-icon><Edit /></el-icon>
            地图编辑
          </el-menu-item>
          <el-menu-item index="/dashboard">
            <el-icon><Monitor /></el-icon>
            运营监控
          </el-menu-item>
        </el-menu>
      </div>
    </el-header>
    <el-main style="padding: 0">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<style>
body {
  margin: 0;
  font-family: 'Microsoft YaHei', sans-serif;
}
.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0 20px;
  height: 50px !important;
}
.header-left {
  display: flex;
  align-items: center;
}
.app-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}
.header-right {
  flex: 1;
  display: flex;
  justify-content: center;
}
.header-menu {
  border-bottom: none !important;
}
</style>
