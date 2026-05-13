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
      <div class="app-header__search-wrap">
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
    </div>
    <div class="app-header__right">
      <el-dropdown trigger="click" @visible-change="onNotifOpen">
        <el-badge :is-dot="hasUnread" class="app-header__badge">
          <el-button circle plain class="app-header__icon-btn" aria-label="通知">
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
          <el-avatar :size="32" class="app-header__avatar">{{ avatarText }}</el-avatar>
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
    <el-dialog
      v-model="searchVisible"
      title="搜索结果"
      width="520px"
      class="global-search-dialog"
      destroy-on-close
      @closed="onSearchDialogClosed"
    >
      <el-skeleton v-if="searchLoading" :rows="6" animated />
      <div v-else class="search-body">
        <p v-if="!searchHasAny" class="search-empty">未找到匹配项。</p>
        <template v-else>
          <section v-if="searchResults.projects.length" class="search-sec">
            <h4 class="search-sec__title">项目</h4>
            <ul class="search-list">
              <li
                v-for="p in searchResults.projects"
                :key="'p-' + p.id"
                class="search-item"
                role="button"
                tabindex="0"
                @click="goProject(p.id)"
                @keydown.enter.prevent="goProject(p.id)"
              >
                <span class="search-item__main">{{ p.name }}</span>
                <span class="search-item__sub">{{ projectStatusLabel(p.status) }}</span>
              </li>
            </ul>
          </section>
          <section v-if="searchResults.tasks.length" class="search-sec">
            <h4 class="search-sec__title">任务</h4>
            <ul class="search-list">
              <li
                v-for="t in searchResults.tasks"
                :key="'t-' + t.id"
                class="search-item"
                role="button"
                tabindex="0"
                @click="goTask(t)"
                @keydown.enter.prevent="goTask(t)"
              >
                <span class="search-item__main">{{ t.title }}</span>
                <span class="search-item__sub">{{ t.project_name }} · #{{ t.id }}</span>
              </li>
            </ul>
          </section>
          <section v-if="searchResults.files.length" class="search-sec">
            <h4 class="search-sec__title">文件</h4>
            <ul class="search-list">
              <li
                v-for="f in searchResults.files"
                :key="'f-' + f.id"
                class="search-item"
                role="button"
                tabindex="0"
                @click="goFile(f)"
                @keydown.enter.prevent="goFile(f)"
              >
                <span class="search-item__main">{{ f.original_name }}</span>
                <span class="search-item__sub">项目 #{{ f.project_id }}</span>
              </li>
            </ul>
          </section>
        </template>
      </div>
    </el-dialog>
  </header>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { Fold, Expand, Search, Bell, ArrowDown } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { useAuthStore } from '@/stores/auth';
import * as api from '@/api/services';
import { PROJECT_STATUS_LABEL } from '@/utils/labels';

defineProps({
  collapsed: { type: Boolean, default: false },
});
defineEmits(['toggle-sidebar']);

const router = useRouter();
const auth = useAuthStore();

const kw = ref('');
const notifications = ref([]);
const searchVisible = ref(false);
const searchLoading = ref(false);
const searchResults = reactive({
  projects: [],
  tasks: [],
  files: [],
});

const navLinks = [
  { to: '/', label: '仪表盘' },
  { to: '/projects', label: '项目' },
  { to: '/tasks', label: '任务' },
  { to: '/files', label: '文件' },
  { to: '/logs', label: '日志' },
];

const avatarText = computed(() => (auth.user?.name || '用').slice(0, 1));
const hasUnread = computed(() => notifications.value.some((n) => !n.is_read));
const searchHasAny = computed(
  () =>
    searchResults.projects.length + searchResults.tasks.length + searchResults.files.length > 0,
);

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
  searchVisible.value = true;
  searchLoading.value = true;
  searchResults.projects = [];
  searchResults.tasks = [];
  searchResults.files = [];
  try {
    const data = await api.globalSearchApi({ q, type: 'all' });
    searchResults.projects = Array.isArray(data.projects) ? data.projects : [];
    searchResults.tasks = Array.isArray(data.tasks) ? data.tasks : [];
    searchResults.files = Array.isArray(data.files) ? data.files : [];
  } catch (e) {
    searchVisible.value = false;
    ElMessage.error(e.message || '搜索失败');
  } finally {
    searchLoading.value = false;
  }
}

function projectStatusLabel(s) {
  return PROJECT_STATUS_LABEL[s] || s || '—';
}

function onSearchDialogClosed() {
  searchResults.projects = [];
  searchResults.tasks = [];
  searchResults.files = [];
}

function goProject(id) {
  searchVisible.value = false;
  router.push({ name: 'project-detail', params: { id } });
}

function goTask(t) {
  searchVisible.value = false;
  router.push({
    name: 'tasks',
    query: { project_id: String(t.project_id), open_task: String(t.id) },
  });
}

function goFile(f) {
  searchVisible.value = false;
  router.push({
    name: 'files',
    query: { project_id: String(f.project_id), file_id: String(f.id) },
  });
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
  padding: 0 18px 0 14px;
  background: $pm-header-glass;
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.65);
  box-shadow: 0 1px 0 rgba(255, 255, 255, 0.9) inset;
}

.app-header__left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.app-header__collapse {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border: none;
  border-radius: $pm-radius-sm;
  background: rgba(255, 255, 255, 0.55);
  color: $pm-navy;
  cursor: pointer;
  box-shadow: 0 0 0 1px rgba(30, 50, 90, 0.08);
  transition:
    background 0.15s ease-out,
    transform 0.12s ease-out;

  &:hover {
    background: rgba(255, 255, 255, 0.9);
  }

  &:active {
    transform: scale(0.96);
  }
}

.app-header__brand {
  font-weight: 500;
  font-size: 15px;
  letter-spacing: -0.03em;
  color: rgba(30, 50, 90, 0.92);
  white-space: nowrap;
}

.app-header__nav {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-left: 6px;
}

.app-header__nav-link {
  padding: 7px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 400;
  color: rgba(45, 45, 45, 0.72);
  transition:
    color 0.15s ease-out,
    background 0.15s ease-out,
    box-shadow 0.15s ease-out;

  &:hover {
    color: rgba(30, 50, 90, 0.95);
    background: rgba(255, 255, 255, 0.65);
  }

  &.router-link-active {
    color: rgba(30, 50, 90, 1);
    background: rgba(255, 255, 255, 0.85);
    box-shadow:
      0 0 0 1px rgba(30, 50, 90, 0.12),
      0 8px 24px rgba(30, 50, 90, 0.08);
  }
}

.app-header__center {
  flex: 1;
  max-width: 440px;
  min-width: 0;
}

.app-header__search-wrap {
  border-radius: 999px;
  padding: 1px;
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.95) 0%,
    rgba(255, 255, 255, 0.4) 40%,
    rgba(30, 50, 90, 0.12) 100%
  );
  box-shadow: 0 4px 20px rgba(30, 50, 90, 0.06);
}

.app-header__search {
  width: 100%;
}

.app-header__search :deep(.el-input__wrapper) {
  border-radius: 999px !important;
  background: rgba(255, 255, 255, 0.88) !important;
  box-shadow: none !important;
  border: none !important;
  padding-left: 14px;
}

.app-header__search :deep(.el-input__inner) {
  color: rgb(35, 40, 55) !important;
}

.app-header__search :deep(.el-input__inner::placeholder) {
  color: rgba(94, 100, 112, 0.55);
}

.app-header__search :deep(.el-input__prefix) {
  color: rgba(30, 50, 90, 0.45);
}

.app-header__right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.app-header__icon-btn {
  border-color: rgba(30, 50, 90, 0.12) !important;
  background: rgba(255, 255, 255, 0.55) !important;
  color: rgba(30, 50, 90, 0.85) !important;
  transition:
    background 0.15s ease-out,
    border-color 0.15s ease-out;

  &:hover {
    background: rgba(255, 255, 255, 0.95) !important;
    border-color: rgba(30, 50, 90, 0.2) !important;
  }
}

.app-header__avatar {
  background: linear-gradient(135deg, rgba(59, 91, 219, 0.35), rgba(30, 50, 90, 0.55)) !important;
  color: #fff !important;
  font-weight: 600;
}

.app-header__user {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px 6px 6px;
  border-radius: 999px;
  cursor: pointer;
  color: rgba(30, 50, 90, 0.9);
  font-size: 14px;
  border: 1px solid rgba(255, 255, 255, 0.75);
  background: rgba(255, 255, 255, 0.5);
  backdrop-filter: blur(8px);
  transition: background 0.15s ease-out;

  &:hover {
    background: rgba(255, 255, 255, 0.85);
  }
}

.hidden-sm {
  @media (max-width: 767px) {
    display: none !important;
  }
}

.notif--unread {
  font-weight: 600;
}

.search-body {
  max-height: min(60vh, 420px);
  overflow-y: auto;
}

.search-empty {
  margin: 0;
  font-size: 14px;
  color: rgba(30, 50, 90, 0.55);
}

.search-sec {
  margin-bottom: 16px;
}

.search-sec__title {
  margin: 0 0 8px;
  font-size: 13px;
  font-weight: 600;
  color: rgba(30, 50, 90, 0.75);
}

.search-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.search-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 10px 12px;
  border-radius: 10px;
  cursor: pointer;
  border: 1px solid rgba(30, 50, 90, 0.08);
  margin-bottom: 8px;
  background: rgba(255, 255, 255, 0.65);
  transition: background 0.12s ease-out;

  &:hover {
    background: rgba(59, 91, 219, 0.08);
  }
}

.search-item__main {
  font-size: 14px;
  font-weight: 500;
  color: rgba(30, 50, 90, 0.95);
}

.search-item__sub {
  font-size: 12px;
  color: rgba(30, 50, 90, 0.5);
}
</style>

<style>
.notif-menu {
  max-width: 320px;
}
</style>
