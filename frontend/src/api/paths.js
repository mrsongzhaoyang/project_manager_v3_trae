/**
 * API 路径：与本仓库 backend 一致，默认前缀 /api/v1（见 api-documentation.md）。
 * 仅当对接非本仓库后端时，才通过 VITE_API_PREFIX（及可选 VITE_PATH_*）调整。
 */
export function apiPrefix() {
  const p = import.meta.env.VITE_API_PREFIX ?? '/api/v1';
  return String(p).replace(/\/$/, '');
}

/** @param {string} suffix 例如 `auth/login/` 或 `/auth/login/` */
export function apiUrl(suffix) {
  const base = apiPrefix();
  const s = suffix.startsWith('/') ? suffix.slice(1) : suffix;
  return `${base}/${s}`.replace(/([^:/])\/{2,}/g, '$1/');
}

/** 各业务路径片段（相对 VITE_API_PREFIX），可选 VITE_PATH_* 覆盖以适配分叉后端 */
export const paths = {
  authLogin: () => apiUrl('auth/login/'),
  authRegister: () => apiUrl('auth/register/'),
  authLogout: () => apiUrl('auth/logout/'),
  tokenRefresh: () => apiUrl('auth/token/refresh/'),
  authPasswordChange: () => apiUrl('auth/password/change/'),
  /** 默认 users/me；另一常见实现为 auth/me */
  usersMe: () => apiUrl(`${import.meta.env.VITE_PATH_ME || 'users/me'}/`),
  /** 默认 dashboard/summary；DRF 常见为 dashboard/stats */
  dashboardSummary: () =>
    apiUrl(`${import.meta.env.VITE_PATH_DASHBOARD || 'dashboard/summary'}/`),
  projects: () => apiUrl('projects/'),
  projectDetail: (id) => apiUrl(`projects/${id}/`),
  projectMembers: (projectId) => apiUrl(`projects/${projectId}/members/`),
  projectMemberDetail: (projectId, memberId) => apiUrl(`projects/${projectId}/members/${memberId}/`),
  projectInviteCandidates: (projectId) => apiUrl(`projects/${projectId}/invite-candidates/`),
  taskBoard: () => apiUrl('tasks/board/'),
  tasksExport: () => apiUrl('tasks/export/'),
  tasks: () => apiUrl('tasks/'),
  taskDetail: (id) => apiUrl(`tasks/${id}/`),
  taskComments: (taskId) => apiUrl(`tasks/${taskId}/comments/`),
  fileCategories: () => apiUrl('files/categories/'),
  projectFiles: (projectId) => apiUrl(`projects/${projectId}/files/`),
  projectFileUpload: (projectId) => apiUrl(`projects/${projectId}/files/upload/`),
  fileDownload: (id) => apiUrl(`files/${id}/download/`),
  fileDetail: (id) => apiUrl(`files/${id}/`),
  activityLogs: () =>
    apiUrl(`${import.meta.env.VITE_PATH_ACTIVITY_LOGS || 'activity-logs'}/`),
  activityLogsExport: () =>
    apiUrl(`${import.meta.env.VITE_PATH_ACTIVITY_LOGS || 'activity-logs'}/export/`),
  notifications: () => apiUrl('notifications/'),
  notificationDetail: (id) => apiUrl(`notifications/${id}/`),
  notificationsReadAll: () =>
    apiUrl(
      `${import.meta.env.VITE_PATH_NOTIF_READ_ALL || 'notifications/read-all'}/`,
    ),
  search: () => apiUrl('search/'),
  adminPermissionCatalog: () => apiUrl('admin/permission-catalog/'),
  adminUsers: () => apiUrl('admin/users/'),
  adminUserDetail: (id) => apiUrl(`admin/users/${id}/`),
};
