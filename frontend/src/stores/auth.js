import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { clearTokens, getAccessToken, setTokens } from '@/api/client';
import * as api from '@/api/services';

function mapUser(u) {
  if (!u) return null;
  const displayName = u.display_name || '';
  const platformRole = u.platform_role || 'member';
  return {
    id: u.id,
    username: u.username,
    email: u.email || '',
    displayName,
    name: displayName || u.username,
    role: u.role || '',
    platformRole,
    /** 平台超级管理员：可创建/删除项目、查看全部项目 */
    isSuperAdmin: platformRole === 'super_admin',
    avatar: u.avatar || '',
  };
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null);

  const isLoggedIn = computed(() => !!getAccessToken());

  async function fetchMe() {
    const raw = await api.fetchMeApi();
    user.value = mapUser(raw);
    return user.value;
  }

  async function login(username, password) {
    if (!String(username).trim() || !String(password).trim()) return false;
    const data = await api.loginApi({
      username: String(username).trim(),
      password,
    });
    setTokens(data.access, data.refresh);
    user.value = mapUser(data.user);
    return true;
  }

  async function logout() {
    await api.logoutApi();
    clearTokens();
    user.value = null;
  }

  async function register(payload) {
    await api.registerApi({
      username: payload.username,
      password: payload.password,
      email: payload.email || '',
      display_name: payload.display_name || '',
    });
    return true;
  }

  async function updateProfile(patch) {
    const body = {};
    if (patch.display_name != null) body.display_name = patch.display_name;
    if (patch.email != null) body.email = patch.email;
    if (patch.avatar != null) body.avatar = patch.avatar;
    const raw = await api.patchMeApi(body);
    user.value = mapUser(raw);
  }

  async function changePassword(oldPassword, newPassword) {
    await api.changePasswordApi({ old_password: oldPassword, new_password: newPassword });
  }

  return { user, isLoggedIn, login, logout, register, fetchMe, updateProfile, changePassword };
});
