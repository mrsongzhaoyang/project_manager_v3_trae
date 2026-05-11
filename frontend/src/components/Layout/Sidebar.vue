<template>
  <aside
    class="app-sidebar"
    :class="{ 'app-sidebar--collapsed': props.collapsed }"
  >
    <el-menu
      :default-active="active"
      :collapse="props.collapsed"
      class="app-sidebar__menu"
      background-color="#1e3a5f"
      text-color="rgba(255,255,255,0.72)"
      active-text-color="#ffffff"
      router
    >
      <el-menu-item index="/">
        <el-icon><Odometer /></el-icon>
        <span>仪表盘</span>
      </el-menu-item>
      <el-menu-item index="/projects">
        <el-icon><FolderOpened /></el-icon>
        <span>项目管理</span>
      </el-menu-item>
      <el-menu-item index="/tasks">
        <el-icon><Tickets /></el-icon>
        <span>任务管理</span>
      </el-menu-item>
      <el-menu-item index="/files">
        <el-icon><Document /></el-icon>
        <span>文件中心</span>
      </el-menu-item>
      <el-menu-item index="/logs">
        <el-icon><Clock /></el-icon>
        <span>活动日志</span>
      </el-menu-item>
      <el-menu-item index="/profile">
        <el-icon><User /></el-icon>
        <span>个人中心</span>
      </el-menu-item>
      <el-menu-item v-if="auth.user?.isSuperAdmin" index="/admin/permissions">
        <el-icon><Setting /></el-icon>
        <span>平台权限</span>
      </el-menu-item>
    </el-menu>
  </aside>
</template>

<script setup>
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import {
  Odometer,
  FolderOpened,
  Tickets,
  Document,
  Clock,
  User,
  Setting,
} from '@element-plus/icons-vue';
import { useAuthStore } from '@/stores/auth';

const props = defineProps({
  collapsed: { type: Boolean, default: false },
});

const route = useRoute();
const auth = useAuthStore();

const active = computed(() => {
  const p = route.path;
  if (p.startsWith('/projects')) return '/projects';
  if (p.startsWith('/admin')) return '/admin/permissions';
  return p;
});
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.app-sidebar {
  width: $pm-sidebar-w;
  flex-shrink: 0;
  background: $pm-primary-dark;
  min-height: calc(100vh - #{$pm-header-h});
  transition: width 0.2s ease-out;

  &--collapsed {
    width: $pm-sidebar-collapsed-w;
  }
}

.app-sidebar__menu {
  border-right: none;
  min-height: calc(100vh - #{$pm-header-h});

  &:not(.el-menu--collapse) {
    width: $pm-sidebar-w;
  }
}

:deep(.el-menu-item) {
  border-left: 3px solid transparent;

  &.is-active {
    background: rgba(255, 255, 255, 0.08) !important;
    border-left-color: $pm-primary-light;
  }

  &:hover {
    background: rgba(255, 255, 255, 0.06) !important;
  }
}

@media (max-width: 767px) {
  .app-sidebar {
    position: fixed;
    left: 0;
    top: $pm-header-h;
    z-index: 90;
    height: calc(100vh - #{$pm-header-h});
    box-shadow: $pm-shadow-md;

    &:not(.app-sidebar--collapsed) {
      width: $pm-sidebar-w;
    }

    &--collapsed {
      width: 0;
      overflow: hidden;
      padding: 0;
    }
  }
}
</style>
