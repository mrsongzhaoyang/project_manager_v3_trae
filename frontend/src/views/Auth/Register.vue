<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-card__brand">
        <div class="auth-card__logo">PM</div>
        <h1 class="auth-card__title">注册账号</h1>
        <p class="auth-card__sub">调用 <code>POST /api/v1/auth/register/</code></p>
      </div>
      <el-form :model="form" label-position="top" @submit.prevent="onSubmit">
        <el-form-item label="用户名">
          <el-input v-model="form.username" autocomplete="username" />
        </el-form-item>
        <el-form-item label="显示姓名（可选）">
          <el-input v-model="form.display_name" autocomplete="name" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" autocomplete="email" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" autocomplete="new-password" show-password />
        </el-form-item>
        <el-button type="primary" class="auth-card__btn" native-type="submit" :loading="loading">
          注册
        </el-button>
      </el-form>
      <div class="auth-card__links">
        <router-link to="/login">已有账号？去登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { useAuthStore } from '@/stores/auth';

const router = useRouter();
const auth = useAuthStore();

const loading = ref(false);
const form = reactive({
  username: '',
  display_name: '',
  email: '',
  password: '',
});

async function onSubmit() {
  if (!form.username.trim() || !form.password.trim()) {
    ElMessage.warning('请填写用户名和密码');
    return;
  }
  loading.value = true;
  try {
    await auth.register({
      username: form.username.trim(),
      password: form.password,
      email: form.email.trim(),
      display_name: form.display_name.trim(),
    });
    ElMessage.success('注册成功，请登录');
    router.push({ name: 'login' });
  } catch (e) {
    ElMessage.error(e.message || '注册失败');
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
  margin-bottom: 24px;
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
  margin-top: 16px;
  text-align: center;
  font-size: 13px;

  a {
    color: $pm-primary-light;
  }
}
</style>
