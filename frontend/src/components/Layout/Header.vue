<template>
  <header class="app-header">
    <div class="app-header__left">
      <button
        type="button"
        class="app-header__collapse"
        aria-label="切换侧栏"
        @click="$emit('toggle-sidebar')"
      >
        <el-icon><Fold v-if="!collapsed" /><Expand v-else /></el-icon>
      </button>
      <span class="app-header__brand">项目管理系统</span>
      <nav class="app-header__nav hidden-sm">
        <router-link v-for="l in navLinks" :key="l.to" :to="l.to" class="app-header__nav-link">
          {{ l.label }}
        </router-link>
      </nav>
    </div>
    <div class="app-header__center hidden-sm">
      <el-input
        v-model="kw"
        placeholder="搜索项目 / 任务 / 文件"
        clearable
        class="app-header__search"
        @keyup.enter="onSearch"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
    </div>
    <div class="app-header__right">
      <el-dropdown trigger="click" @visible-change="onNotifOpen">
        <el-badge :is-dot="hasUnread" class="app-header__badge">
          <el-button circle plain aria-label="通知">
            <el-icon><Bell /></el-icon>
          </el-button>
        </el-badge>
        <template #dropdown>
          <el-dropdown-menu class="notif-menu">
            <template v-if="notifications.length">
              <el-dropdown-item
                v-for="n in notifications"
                :key="n.id"
                @click="markOneRead(n)"
              >
                <span :class="{ 'notif--unread': !n.is_read }">{{ n.text }}</span>
              </el-dropdown-item>
              <el-dropdown-item divided @click="markAllRead">全部标为已读</el-dropdown-item>
            </template>
            <el-dropdown-item v-else disabled>暂无通知</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
      <el-dropdown trigger="click">
        <span class="app-header__user">
          <el-avatar :size="32">{{ avatarText }}</el-avatar>
          <span class="hidden-sm">{{ auth.user?.name }}</span>
          <el-icon><ArrowDown /></el-icon>
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item @click="$router.push('/profile')">个人中心</el-dropdown-item>
            <el-dropdown-item divided @click="onLogout">退出登录</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </header>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { Fold, Expand, Search, Bell, ArrowDown } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { useAuthStore } from '@/stores/auth';
import * as api from '@/api/services';

defineProps({
  collapsed: { type: Boolean, default: false },
});
defineEmits(['toggle-sidebar']);

const router = useRouter();
const auth = useAuthStore();

const kw = ref('');
const notifications = ref([]);

const navLinks = [
  { to: '/', label: '仪表盘' },
  { to: '/projects', label: '项目' },
  { to: '/tasks', label: '任务' },
];

const avatarText = computed(() => (auth.user?.name || '用').slice(0, 1));
const hasUnread = computed(() => notifications.value.some((n) => !n.is_read));

async function loadNotifications() {
  try {
    const data = await api.fetchNotifications({ page_size: 20 });
    notifications.value = data.results || [];
  } catch {
    notifications.value = [];
  }
}

function onNotifOpen(visible) {
  if (visible) loadNotifications();
}

async function markOneRead(n) {
  if (n.is_read) return;
  try {
    await api.patchNotificationApi(n.id, { is_read: true });
    n.is_read = true;
  } catch {
    /* ignore */
  }
}

async function markAllRead() {
  try {
    await api.markAllNotificationsRead();
    notifications.value.forEach((x) => {
      x.is_read = true;
    });
    ElMessage.success('已全部标为已读');
  } catch (e) {
    ElMessage.error(e.message || '操作失败');
  }
}

async function onSearch() {
  const q = kw.value.trim();
  if (!q) return;
  try {
    const data = await api.globalSearchApi({ q, type: 'all' });
    const pc = (data.projects || []).length;
    const tc = (data.tasks || []).length;
    const fc = (data.files || []).length;
    ElMessage.info(`搜索「${q}」：项目 ${pc} 条，任务 ${tc} 条，文件 ${fc} 条（详见接口返回）`);
  } catch (e) {
    ElMessage.error(e.message || '搜索失败');
  }
}

async function onLogout() {
  await auth.logout();
  router.push({ name: 'login' });
}

onMounted(() => {
  loadNotifications();
});
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.app-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  height: $pm-header-h;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 0 20px;
  background: #fff;
  box-shadow: $pm-shadow-lg;
  border-bottom: 1px solid $pm-border;
}

.app-header__left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.app-header__collapse {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: none;
  border-radius: $pm-radius-sm;
  background: $pm-bg-sub;
  color: $pm-text-main;
  cursor: pointer;
  transition: background 0.15s ease-out;

  &:hover {
    background: $pm-bg-hover;
  }
}

.app-header__brand {
  font-weight: 600;
  color: $pm-primary-dark;
  white-space: nowrap;
}

.app-header__nav {
  display: flex;
  gap: 8px;
  margin-left: 8px;
}

.app-header__nav-link {
  padding: 6px 10px;
  border-radius: $pm-radius-sm;
  font-size: 13px;
  color: $pm-text-sub;
  transition:
    color 0.15s ease-out,
    background 0.15s ease-out;

  &:hover {
    color: $pm-primary-light;
    background: $pm-bg-sub;
  }

  &.router-link-active {
    color: $pm-primary-dark;
    background: rgba(59, 130, 246, 0.12);
  }
}

.app-header__center {
  flex: 1;
  max-width: 420px;
}

.app-header__search {
  width: 100%;
}

.app-header__right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.app-header__badge :deep(.el-button) {
  border-color: $pm-border;
}

.app-header__user {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: $pm-text-main;
  font-size: 14px;
}

.hidden-sm {
  @media (max-width: 767px) {
    display: none !important;
  }
}

.notif--unread {
  font-weight: 600;
}
</style>

<style>
.notif-menu {
  max-width: 320px;
}
</style>
