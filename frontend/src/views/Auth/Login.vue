<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-card__brand">
        <div class="auth-card__logo">PM</div>
        <h1 class="auth-card__title">项目管理系统</h1>
        <p class="auth-card__sub">
          演示：<strong>demo</strong> 为平台超级管理员（可看全部项目）；<strong>zhangsan</strong> 等为普通用户内项目角色不同。密码均为
          demo123。需先 <code>seed_demo</code>。
        </p>
      </div>
      <el-form :model="form" label-position="top" class="auth-card__form" @submit.prevent="onSubmit">
        <el-form-item label="用户名">
          <el-input v-model="form.username" autocomplete="username" placeholder="用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            autocomplete="current-password"
            placeholder="密码"
            show-password
          />
        </el-form-item>
        <el-button type="primary" class="auth-card__btn" native-type="submit" :loading="loading">
          登录
        </el-button>
      </el-form>
      <div class="auth-card__links">
        <router-link to="/register">注册账号</router-link>
        <span class="sep">|</span>
        <span class="muted">忘记密码请联系管理员</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { useAuthStore } from '@/stores/auth';

const router = useRouter();
const route = useRoute();
const auth = useAuthStore();

const loading = ref(false);
const form = reactive({
  username: 'demo',
  password: 'demo123',
});

async function onSubmit() {
  if (!form.username.trim() || !form.password) {
    ElMessage.warning('请输入用户名和密码');
    return;
  }
  loading.value = true;
  try {
    await auth.login(form.username.trim(), form.password);
    ElMessage.success('登录成功');
    const redirect = route.query.redirect || '/';
    router.push(String(redirect));
  } catch (e) {
    ElMessage.error(e.message || '登录失败');
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: linear-gradient(135deg, $pm-primary-dark 0%, #2563eb 55%, $pm-primary-light 100%);
}

.auth-card {
  width: 100%;
  max-width: 420px;
  background: #fff;
  border-radius: $pm-radius-xl;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  padding: 36px 32px 28px;
}

.auth-card__brand {
  text-align: center;
  margin-bottom: 28px;
}

.auth-card__logo {
  width: 56px;
  height: 56px;
  margin: 0 auto 12px;
  border-radius: 14px;
  background: rgba(30, 58, 95, 0.08);
  color: $pm-primary-dark;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  letter-spacing: 0.05em;
}

.auth-card__title {
  margin: 0;
  font-size: 22px;
  font-weight: 600;
  color: $pm-text-main;
}

.auth-card__sub {
  margin: 8px 0 0;
  font-size: 13px;
  color: $pm-text-sub;
}

.auth-card__btn {
  width: 100%;
  margin-top: 8px;
}

.auth-card__links {
  margin-top: 20px;
  text-align: center;
  font-size: 13px;
  color: $pm-text-sub;

  a {
    color: $pm-primary-light;
  }

  .sep {
    margin: 0 8px;
    color: $pm-border;
  }

  .muted {
    color: $pm-text-weak;
  }
}
</style>
