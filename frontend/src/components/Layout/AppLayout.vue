<template>
  <div class="app-layout">
    <AppHeader :collapsed="sidebarCollapsed" @toggle-sidebar="sidebarCollapsed = !sidebarCollapsed" />
    <div class="app-layout__body">
      <AppSidebar :collapsed="sidebarCollapsed" />
      <main class="app-layout__main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { getAccessToken } from '@/api/client';
import { useAuthStore } from '@/stores/auth';
import AppHeader from './Header.vue';
import AppSidebar from './Sidebar.vue';

const sidebarCollapsed = ref(false);
const auth = useAuthStore();

onMounted(async () => {
  if (getAccessToken() && !auth.user) {
    try {
      await auth.fetchMe();
    } catch {
      /* 路由守卫会处理未授权 */
    }
  }
});
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.app-layout {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: $pm-bg-main;
}

.app-layout__body {
  display: flex;
  flex: 1;
  min-height: 0;
  margin-top: $pm-header-h;
}

.app-layout__main {
  flex: 1;
  min-width: 0;
  padding: 24px;
  overflow: auto;
  background: $pm-bg-main;
}

@media (max-width: 767px) {
  .app-layout__main {
    padding: 16px;
  }
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease-out;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
