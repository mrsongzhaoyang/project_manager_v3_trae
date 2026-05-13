<template>
  <aside
    class="app-sidebar"
    :class="{ 'app-sidebar--collapsed': props.collapsed }"
  >
    <div class="app-sidebar__glow" aria-hidden="true" />
    <el-menu
      :default-active="active"
      :collapse="props.collapsed"
      class="app-sidebar__menu"
      background-color="transparent"
      text-color="rgba(30,50,90,0.72)"
      active-text-color="rgba(30,50,90,0.98)"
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
  position: relative;
  width: $pm-sidebar-w;
  flex-shrink: 0;
  background: $pm-sidebar-bg;
  min-height: calc(100vh - #{$pm-header-h});
  transition: width 0.22s ease-out;
  border-right: 1px solid rgba(255, 255, 255, 0.65);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  box-shadow: 4px 0 40px rgba(30, 50, 90, 0.06);

  &--collapsed {
    width: $pm-sidebar-collapsed-w;
  }
}

.app-sidebar__glow {
  pointer-events: none;
  position: absolute;
  inset: 0;
  background: radial-gradient(
    120% 80% at 0% 0%,
    rgba(59, 91, 219, 0.12) 0%,
    transparent 55%
  );
  opacity: 0.9;
}

.app-sidebar__menu {
  position: relative;
  z-index: 1;
  border-right: none;
  min-height: calc(100vh - #{$pm-header-h});
  --el-menu-bg-color: transparent;
  --el-menu-hover-bg-color: rgba(255, 255, 255, 0.55);

  &:not(.el-menu--collapse) {
    width: $pm-sidebar-w;
  }
}

:deep(.el-menu-item) {
  margin: 4px 10px;
  border-radius: $pm-radius;
  border-left: none !important;

  &.is-active {
    background: linear-gradient(90deg, rgba(255, 255, 255, 0.95), rgba(255, 255, 255, 0.45)) !important;
    box-shadow:
      0 0 0 1px rgba(30, 50, 90, 0.1),
      0 12px 32px rgba(30, 50, 90, 0.08);
  }

  &:hover {
    background: rgba(255, 255, 255, 0.5) !important;
  }
}

:deep(.el-menu--collapse .el-menu-item) {
  margin: 4px 8px;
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
      border: none;
    }
  }
}
</style>
