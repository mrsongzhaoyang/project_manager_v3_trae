<template>
  <AuthHeroLayout
    dense
    brand-short="PM"
    badge-text="开启协作"
    headline="千里之行，始于足下"
    subline="注册后即可加入项目；任务、文件与日志可追溯。"
    cta-label="已有账号，去登录"
    :cta-route="{ name: 'login' }"
  >
    <el-form :model="form" label-position="top" class="auth-form-rivr auth-form-register" @submit.prevent="onSubmit">
      <el-form-item label="用户名">
        <el-input v-model="form.username" autocomplete="username" placeholder="登录名" />
      </el-form-item>
      <div class="register-grid-2">
        <el-form-item label="显示姓名（可选）">
          <el-input v-model="form.display_name" autocomplete="name" placeholder="展示名" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" autocomplete="email" placeholder="邮箱" />
        </el-form-item>
      </div>
      <el-form-item label="密码">
        <el-input
          v-model="form.password"
          type="password"
          autocomplete="new-password"
          placeholder="至少 1 位（演示）"
          show-password
        />
      </el-form-item>
      <button
        type="submit"
        class="mt-0.5 w-full rounded-full bg-[rgba(30,50,90,0.88)] py-2.5 text-[14px] font-normal text-white transition hover:bg-[rgba(30,50,90,1)] disabled:opacity-50 sm:py-3 sm:text-[15px]"
        :disabled="loading"
      >
        {{ loading ? '提交中…' : '注册' }}
      </button>
    </el-form>

    <template #footer>
      <RouterLink class="text-[rgba(30,50,90,0.75)] transition hover:text-[rgba(30,50,90,1)]" :to="{ name: 'login' }">
        返回登录
      </RouterLink>
    </template>
  </AuthHeroLayout>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { useAuthStore } from '@/stores/auth';
import AuthHeroLayout from '@/components/Auth/AuthHeroLayout.vue';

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
    const okLogin = await auth.login(form.username.trim(), form.password);
    if (!okLogin) {
      ElMessage.success('注册成功，请登录');
      router.push({ name: 'login' });
      return;
    }
    ElMessage.success('注册成功，已自动登录');
    router.push({ name: 'dashboard' });
  } catch (e) {
    ElMessage.error(e.message || '注册失败');
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.register-grid-2 {
  display: grid;
  gap: 0 12px;
  grid-template-columns: 1fr;
}

@media (min-width: 480px) {
  .register-grid-2 {
    grid-template-columns: 1fr 1fr;
  }
}

.auth-form-register :deep(.el-form-item) {
  margin-bottom: 6px;
}

@media (min-width: 640px) {
  .auth-form-register :deep(.el-form-item) {
    margin-bottom: 10px;
  }
}

.auth-form-register :deep(.el-form-item__label) {
  font-size: 12px;
  line-height: 1.3;
  padding-bottom: 2px !important;
}

.auth-form-register :deep(.el-input__wrapper) {
  min-height: 36px;
  padding-top: 4px;
  padding-bottom: 4px;
}
</style>
