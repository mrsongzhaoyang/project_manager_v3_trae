import axios from 'axios';

const STORAGE_ACCESS = 'pm_access_token';
const STORAGE_REFRESH = 'pm_refresh_token';

export function getAccessToken() {
  return localStorage.getItem(STORAGE_ACCESS);
}

export function getRefreshToken() {
  return localStorage.getItem(STORAGE_REFRESH);
}

export function setTokens(access, refresh) {
  localStorage.setItem(STORAGE_ACCESS, access);
  if (refresh) {
    localStorage.setItem(STORAGE_REFRESH, refresh);
  }
}

export function clearTokens() {
  localStorage.removeItem(STORAGE_ACCESS);
  localStorage.removeItem(STORAGE_REFRESH);
}

/**
 * Base URL：只填「站点根」，例如 http://127.0.0.1:8000，不要带 /api/v1。
 * 开发环境可留空，使用相对路径（由 VITE_API_PREFIX + paths）+ Vite 代理。
 */
function normalizeApiOrigin(raw) {
  if (!raw || typeof raw !== 'string') return '';
  let u = raw.trim().replace(/\/$/, '');
  // 误把 api 前缀写进 baseURL 会与 paths 重复 -> Django 404
  for (const tail of ['/api/v1', '/api']) {
    if (u.endsWith(tail)) {
      u = u.slice(0, -tail.length);
      break;
    }
  }
  return u.replace(/\/$/, '');
}

const baseURL = normalizeApiOrigin(import.meta.env.VITE_API_BASE_URL);

const http = axios.create({
  baseURL,
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
});

http.interceptors.request.use((config) => {
  const t = getAccessToken();
  if (t) {
    config.headers.Authorization = `Bearer ${t}`;
  }
  return config;
});

http.interceptors.response.use(
  (response) => {
    if (response.config.responseType === 'blob') {
      return response;
    }
    const payload = response.data;
    if (payload && typeof payload === 'object' && Object.prototype.hasOwnProperty.call(payload, 'code')) {
      if (payload.code !== 0) {
        const err = new Error(payload.message || '请求失败');
        err.code = payload.code;
        err.errors = payload.errors;
        return Promise.reject(err);
      }
      response.data = payload.data;
    }
    return response;
  },
  (error) => {
    const status = error.response?.status;
    if (status === 401) {
      clearTokens();
      import('@/router').then((m) => {
        const r = m.default;
        const cur = r.currentRoute.value;
        if (cur && cur.name !== 'login' && cur.name !== 'register') {
          r.push({ name: 'login', query: { redirect: cur.fullPath } });
        }
      });
    }
    const d = error.response?.data;
    if (d && typeof d === 'object') {
      let msg = '';
      if (d.message) msg = String(d.message);
      else if (d.detail != null) {
        const det = d.detail;
        msg = typeof det === 'string' ? det : Array.isArray(det) ? det.map((x) => String(x)).join(', ') : '';
      } else if (Array.isArray(d.non_field_errors)) {
        msg = d.non_field_errors.map((x) => String(x)).join(', ');
      }
      if (msg) {
        const err = new Error(msg);
        err.code = d.code;
        err.errors = d.errors;
        return Promise.reject(err);
      }
    }
    return Promise.reject(error);
  },
);

export default http;
