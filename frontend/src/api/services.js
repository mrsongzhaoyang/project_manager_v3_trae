import http from './client';
import { paths } from './paths';

/** @param {string} iso */
export function formatDateOnly(iso) {
  if (!iso) return '';
  return String(iso).slice(0, 10);
}

/** @param {string} iso */
export function formatDateTime(iso) {
  if (!iso) return '';
  const s = String(iso);
  if (s.length >= 19) return s.slice(0, 19).replace('T', ' ');
  return s;
}

export async function loginApi(body) {
  const { data } = await http.post(paths.authLogin(), body);
  return data;
}

export async function registerApi(body) {
  const { data } = await http.post(paths.authRegister(), body);
  return data;
}

export async function logoutApi() {
  try {
    await http.post(paths.authLogout(), {});
  } catch {
    /* ignore */
  }
}

export async function fetchMeApi() {
  const { data } = await http.get(paths.usersMe());
  return data;
}

export async function patchMeApi(body) {
  const { data } = await http.patch(paths.usersMe(), body);
  return data;
}

export async function fetchDashboardSummary(params = {}) {
  const { data } = await http.get(paths.dashboardSummary(), { params });
  return data;
}

export async function fetchProjects(params = {}) {
  const { data } = await http.get(paths.projects(), { params });
  return data;
}

export async function createProjectApi(body) {
  const { data } = await http.post(paths.projects(), body);
  return data;
}

export async function fetchProjectDetail(id) {
  const { data } = await http.get(paths.projectDetail(id));
  return data;
}

export async function patchProjectApi(id, body) {
  const { data } = await http.patch(paths.projectDetail(id), body);
  return data;
}

export async function fetchProjectMembers(projectId) {
  const { data } = await http.get(paths.projectMembers(projectId));
  return Array.isArray(data) ? data : data?.results ?? [];
}

export async function inviteProjectMemberApi(projectId, body) {
  const { data } = await http.post(paths.projectMembers(projectId), body);
  return data;
}

export async function fetchInviteCandidates(projectId, params = {}) {
  const { data } = await http.get(paths.projectInviteCandidates(projectId), { params });
  return data;
}

export async function createTaskApi(body) {
  const { data } = await http.post(paths.tasks(), body);
  return data;
}

export async function fetchTaskBoard(projectId, params = {}) {
  const { data } = await http.get(paths.taskBoard(), {
    params: { project_id: projectId, ...params },
  });
  return data;
}

/** 与看板相同筛选参数；返回 CSV 文件流并触发浏览器下载 */
export async function exportTasksCsv(projectId, filters = {}) {
  const res = await http.get(paths.tasksExport(), {
    params: { project_id: projectId, ...filters },
    responseType: 'blob',
  });
  const blob = res.data;
  if (blob instanceof Blob && blob.type && blob.type.includes('application/json')) {
    const text = await blob.text();
    let msg = '导出失败';
    try {
      const j = JSON.parse(text);
      msg = j.message || j.detail || msg;
    } catch {
      /* ignore */
    }
    throw new Error(typeof msg === 'string' ? msg : '导出失败');
  }
  const url = window.URL.createObjectURL(new Blob([blob]));
  const a = document.createElement('a');
  a.href = url;
  a.download = `tasks_project_${projectId}.csv`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

export async function fetchTaskDetail(id) {
  const { data } = await http.get(paths.taskDetail(id));
  return data;
}

export async function patchTaskApi(id, body) {
  const { data } = await http.patch(paths.taskDetail(id), body);
  return data;
}

export async function deleteTaskApi(id) {
  const { data } = await http.delete(paths.taskDetail(id));
  return data;
}

export async function deleteProjectApi(id) {
  const { data } = await http.delete(paths.projectDetail(id));
  return data;
}

export async function removeProjectMemberApi(projectId, memberId) {
  const { data } = await http.delete(paths.projectMemberDetail(projectId, memberId));
  return data;
}

export async function changePasswordApi(body) {
  const { data } = await http.post(paths.authPasswordChange(), body);
  return data;
}

export async function fetchTaskComments(taskId, params = {}) {
  const { data } = await http.get(paths.taskComments(taskId), {
    params: { page_size: 100, ...params },
  });
  return data;
}

export async function createTaskComment(taskId, body) {
  const { data } = await http.post(paths.taskComments(taskId), body);
  return data;
}

export async function fetchFileCategories() {
  const { data } = await http.get(paths.fileCategories());
  return data;
}

export async function fetchProjectFiles(projectId, params = {}) {
  const { data } = await http.get(paths.projectFiles(projectId), { params });
  return data;
}

export async function uploadProjectFile(projectId, formData) {
  const { data } = await http.post(paths.projectFileUpload(projectId), formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}

export async function deleteFileApi(id) {
  const { data } = await http.delete(paths.fileDetail(id));
  return data;
}

export async function downloadFileById(fileId, filename) {
  const res = await http.get(paths.fileDownload(fileId), { responseType: 'blob' });
  const blob = new Blob([res.data]);
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename || 'download';
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

/** 用于预览：返回 Blob（不触发下载） */
export async function fetchFileBlob(fileId) {
  const res = await http.get(paths.fileDownload(fileId), { responseType: 'blob' });
  return res.data;
}

export async function fetchActivityLogs(params = {}) {
  const { data } = await http.get(paths.activityLogs(), { params });
  return data;
}

/** 返回原始 axios 响应（CSV 文件流，非 JSON 信封） */
export function exportActivityLogsRequest(body) {
  return http.post(paths.activityLogsExport(), body, { responseType: 'blob' });
}

export async function fetchNotifications(params = {}) {
  const { data } = await http.get(paths.notifications(), { params });
  return data;
}

export async function patchNotificationApi(id, body) {
  const { data } = await http.patch(paths.notificationDetail(id), body);
  return data;
}

export async function markAllNotificationsRead() {
  const { data } = await http.post(paths.notificationsReadAll(), {});
  return data;
}

export async function globalSearchApi(params) {
  const { data } = await http.get(paths.search(), { params });
  return data;
}

export async function fetchAdminPermissionCatalog() {
  const { data } = await http.get(paths.adminPermissionCatalog());
  return data;
}

export async function fetchAdminUsers(params = {}) {
  const { data } = await http.get(paths.adminUsers(), { params });
  return data;
}

export async function patchAdminUserApi(id, body) {
  const { data } = await http.patch(paths.adminUserDetail(id), body);
  return data;
}
