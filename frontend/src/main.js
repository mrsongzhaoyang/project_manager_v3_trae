import { createApp } from 'vue';
import { createPinia } from 'pinia';
import ElementPlus from 'element-plus';
import zhCn from 'element-plus/es/locale/lang/zh-cn';
import 'element-plus/dist/index.css';

import App from './App.vue';
import router from './router';
import './assets/styles/tailwind.css';
import './assets/styles/global.scss';
import { getAccessToken } from '@/api/client';
import { useAuthStore } from '@/stores/auth';

const app = createApp(App);
const pinia = createPinia();

app.use(pinia);
app.use(router);
app.use(ElementPlus, { locale: zhCn, size: 'default' });

app.mount('#app');

router.isReady().then(async () => {
  if (!getAccessToken()) return;
  const auth = useAuthStore();
  try {
    await auth.fetchMe();
  } catch {
    /* 401 由拦截器处理 */
  }
});
