<template>
  <div class="app-layout">
    <AppHeader :collapsed="sidebarCollapsed" @toggle-sidebar="sidebarCollapsed = !sidebarCollapsed" />
    <div class="app-layout__body">
      <AppSidebar :collapsed="sidebarCollapsed" />
      <main class="app-layout__main">
        <div class="app-layout__mesh" aria-hidden="true" />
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
  position: relative;
  flex: 1;
  min-width: 0;
  padding: 24px;
  overflow: auto;
  background: transparent;
}

.app-layout__mesh {
  pointer-events: none;
  position: fixed;
  top: $pm-header-h;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 0;
  background:
    radial-gradient(ellipse 80% 50% at 80% 20%, rgba(59, 91, 219, 0.08), transparent 50%),
    radial-gradient(ellipse 60% 40% at 10% 80%, rgba(16, 185, 129, 0.06), transparent 45%),
    linear-gradient(180deg, rgba(255, 255, 255, 0.35) 0%, transparent 40%);
}

.app-layout__main > :not(.app-layout__mesh) {
  position: relative;
  z-index: 1;
}

@media (max-width: 767px) {
  .app-layout__main {
    padding: 16px;
  }
}

.fade-enter-active,
.fade-leave-active {
  transition:
    opacity 0.22s ease-out,
    transform 0.22s ease-out;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
