<template>
  <AuthHeroLayout
    brand-short="PM"
    badge-text="智慧协作"
    headline="工欲善其事，必先利其器"
    subline="在这里统一管理项目、任务与文件；权限清晰、进度可追、操作留痕，让团队把心力放在交付本身。"
    cta-label="注册账号"
    :cta-route="{ name: 'register' }"
  >
    <el-form :model="form" label-position="top" class="auth-form-rivr" @submit.prevent="onSubmit">
      <el-form-item label="用户名">
        <el-input v-model="form.username" autocomplete="username" placeholder="用户名" size="large" />
      </el-form-item>
      <el-form-item label="密码">
        <el-input
          v-model="form.password"
          type="password"
          autocomplete="current-password"
          placeholder="密码"
          size="large"
          show-password
        />
      </el-form-item>
      <button
        type="submit"
        class="mt-2 w-full rounded-full bg-[rgba(30,50,90,0.88)] py-3 text-[15px] font-normal text-white transition hover:bg-[rgba(30,50,90,1)] disabled:opacity-50"
        :disabled="loading"
      >
        {{ loading ? '登录中…' : '登录' }}
      </button>
    </el-form>

    <template #footer>
      <RouterLink class="text-[rgba(30,50,90,0.75)] transition hover:text-[rgba(30,50,90,1)]" :to="{ name: 'register' }">
        还没有账号？去注册
      </RouterLink>
      <span class="text-[#5E6470]/40">·</span>
      <span class="text-[#5E6470]/70">忘记密码请联系管理员</span>
    </template>
  </AuthHeroLayout>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { useAuthStore } from '@/stores/auth';
import AuthHeroLayout from '@/components/Auth/AuthHeroLayout.vue';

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

<style scoped>
.auth-form-rivr :deep(.el-form-item) {
  margin-bottom: 12px;
}

@media (min-width: 640px) {
  .auth-form-rivr :deep(.el-form-item) {
    margin-bottom: 18px;
  }
}
</style>
