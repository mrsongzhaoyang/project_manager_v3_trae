import { createRouter, createWebHistory } from 'vue-router';
import { getAccessToken } from '@/api/client';
import { useAuthStore } from '@/stores/auth';

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/Auth/Login.vue'),
    meta: { public: true, title: '登录' },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/views/Auth/Register.vue'),
    meta: { public: true, title: '注册' },
  },
  {
    path: '/',
    component: () => import('@/components/Layout/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '仪表盘' },
      },
      {
        path: 'projects',
        name: 'projects',
        component: () => import('@/views/Project/ProjectList.vue'),
        meta: { title: '项目管理' },
      },
      {
        path: 'projects/:id',
        name: 'project-detail',
        component: () => import('@/views/Project/ProjectDetail.vue'),
        meta: { title: '项目详情' },
      },
      {
        path: 'tasks',
        name: 'tasks',
        component: () => import('@/views/Task/TaskBoardPage.vue'),
        meta: { title: '任务管理' },
      },
      {
        path: 'files',
        name: 'files',
        component: () => import('@/views/File/FileCenter.vue'),
        meta: { title: '文件中心' },
      },
      {
        path: 'logs',
        name: 'logs',
        component: () => import('@/views/Log/ActivityLogPage.vue'),
        meta: { title: '活动日志' },
      },
      {
        path: 'profile',
        name: 'profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人中心' },
      },
      {
        path: 'admin/permissions',
        name: 'admin-permissions',
        component: () => import('@/views/Admin/PermissionCenter.vue'),
        meta: { title: '平台权限', requiresSuperAdmin: true },
      },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

router.beforeEach(async (to, _from, next) => {
  const title = to.meta.title ? `${to.meta.title} · 项目管理系统` : '项目管理系统';
  document.title = title;

  if (to.meta.public) {
    if (getAccessToken() && (to.name === 'login' || to.name === 'register')) {
      next({ name: 'dashboard' });
      return;
    }
    next();
    return;
  }

  if (to.meta.requiresAuth && !getAccessToken()) {
    next({ name: 'login', query: { redirect: to.fullPath } });
    return;
  }

  if (to.meta.requiresSuperAdmin) {
    const auth = useAuthStore();
    if (!getAccessToken()) {
      next({ name: 'login', query: { redirect: to.fullPath } });
      return;
    }
    if (!auth.user) {
      try {
        await auth.fetchMe();
      } catch {
        next({ name: 'login', query: { redirect: to.fullPath } });
        return;
      }
    }
    if (!auth.user?.isSuperAdmin) {
      next({ name: 'dashboard' });
      return;
    }
  }

  next();
});

export default router;
