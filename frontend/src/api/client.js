import axios from 'axios';
import { paths } from './paths';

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

function normalizeApiOrigin(raw) {
  if (!raw || typeof raw !== 'string') return '';
  let u = raw.trim().replace(/\/$/, '');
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

let refreshInFlight = null;
const failedQueue = [];

function processQueue(error, token = null) {
  failedQueue.forEach((p) => {
    if (error) p.reject(error);
    else p.resolve(token);
  });
  failedQueue.length = 0;
}

function unwrapEnvelopePayload(payload) {
  if (payload && typeof payload === 'object' && Object.prototype.hasOwnProperty.call(payload, 'code')) {
    if (payload.code !== 0) {
      const err = new Error(payload.message || '请求失败');
      err.code = payload.code;
      err.errors = payload.errors;
      throw err;
    }
    return payload.data;
  }
  return payload;
}

async function postRefreshAccessToken() {
  const refresh = getRefreshToken();
  if (!refresh) {
    throw new Error('无刷新令牌');
  }
  const url = `${baseURL || ''}${paths.tokenRefresh()}`.replace(/([^:])\/{2,}/g, '$1/');
  try {
    const res = await axios.post(
      url,
      { refresh },
      {
        headers: { 'Content-Type': 'application/json' },
        timeout: 20000,
      },
    );
    const data = unwrapEnvelopePayload(res.data);
    const access = data?.access;
    if (!access) {
      throw new Error('刷新令牌失败');
    }
    setTokens(access, refresh);
    return access;
  } catch (e) {
    if (!e.response) {
      throw e instanceof Error ? e : new Error('刷新令牌失败');
    }
    const d = e.response?.data;
    const msg = d && typeof d === 'object' && typeof d.message === 'string' ? d.message : '刷新令牌失败';
    throw new Error(msg);
  }
}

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
  async (error) => {
    const status = error.response?.status;
    const originalRequest = error.config || {};
    const url = String(originalRequest.url || '');
    const isRefreshCall = url.includes('token/refresh');
    const isPublicAuth = url.includes('/auth/login/') || url.includes('/auth/register/');

    if (status === 401) {
      if (isRefreshCall) {
        clearTokens();
        import('@/router').then((m) => {
          const r = m.default;
          const cur = r.currentRoute.value;
          if (cur && cur.name !== 'login' && cur.name !== 'register') {
            r.push({ name: 'login', query: { redirect: cur.fullPath } });
          }
        });
        const d = error.response?.data;
        const msg =
          d && typeof d === 'object' && d.message
            ? String(d.message)
            : '登录已过期，请重新登录';
        return Promise.reject(new Error(msg));
      }

      const canRefresh =
        !isPublicAuth && !originalRequest._pmRefreshAttempted && Boolean(getRefreshToken());

      if (canRefresh) {
        originalRequest._pmRefreshAttempted = true;
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
          if (!refreshInFlight) {
            refreshInFlight = postRefreshAccessToken()
              .then((access) => {
                processQueue(null, access);
                return access;
              })
              .catch((e) => {
                processQueue(e, null);
                clearTokens();
                import('@/router').then((m) => {
                  const r = m.default;
                  const cur = r.currentRoute.value;
                  if (cur && cur.name !== 'login' && cur.name !== 'register') {
                    r.push({ name: 'login', query: { redirect: cur.fullPath } });
                  }
                });
                throw e;
              })
              .finally(() => {
                refreshInFlight = null;
              });
          }
        })
          .then((access) => {
            originalRequest.headers = originalRequest.headers || {};
            originalRequest.headers.Authorization = `Bearer ${access}`;
            return http(originalRequest);
          })
          .catch((e) => Promise.reject(e instanceof Error ? e : new Error('会话已失效')));
      }

      if (!isPublicAuth) {
        clearTokens();
        import('@/router').then((m) => {
          const r = m.default;
          const cur = r.currentRoute.value;
          if (cur && cur.name !== 'login' && cur.name !== 'register') {
            r.push({ name: 'login', query: { redirect: cur.fullPath } });
          }
        });
      }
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
