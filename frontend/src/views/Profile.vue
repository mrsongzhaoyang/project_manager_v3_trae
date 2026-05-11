<template>
  <div class="page-wrap">
    <h1 class="page-title">个人中心</h1>
    <p class="page-sub">资料来自 <code>GET/PATCH /api/v1/users/me/</code>。</p>

    <el-skeleton v-if="loading" :rows="4" animated />
    <AppCard v-else title="基本资料">
      <el-form :model="form" label-width="96px" style="max-width: 520px">
        <el-form-item label="显示姓名">
          <el-input v-model="form.display_name" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item label="平台角色">
          <el-input v-model="form.platform_role_label" disabled />
        </el-form-item>
        <el-form-item label="业务标签">
          <el-input v-model="form.role" disabled />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="saving" @click="save">保存</el-button>
          <el-button @click="reset">重置</el-button>
        </el-form-item>
      </el-form>
    </AppCard>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue';
import { ElMessage } from 'element-plus';
import AppCard from '@/components/Common/AppCard.vue';
import { useAuthStore } from '@/stores/auth';

const auth = useAuthStore();
const loading = ref(true);
const saving = ref(false);

const form = reactive({
  display_name: '',
  email: '',
  role: '',
  platform_role_label: '',
});

function fillFromUser() {
  const u = auth.user;
  if (!u) return;
  form.display_name = u.displayName || '';
  form.email = u.email || '';
  form.role = u.role || '';
  form.platform_role_label = u.isSuperAdmin ? '超级管理员' : '普通用户';
}

onMounted(async () => {
  loading.value = true;
  try {
    await auth.fetchMe();
    fillFromUser();
  } catch (e) {
    ElMessage.error(e.message || '加载失败');
  } finally {
    loading.value = false;
  }
});

async function save() {
  saving.value = true;
  try {
    await auth.updateProfile({
      display_name: form.display_name,
      email: form.email,
    });
    ElMessage.success('已保存');
    fillFromUser();
  } catch (e) {
    ElMessage.error(e.message || '保存失败');
  } finally {
    saving.value = false;
  }
}

function reset() {
  fillFromUser();
}
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.page-title {
  font-size: 28px;
  font-weight: 600;
  margin: 0 0 8px;
  color: $pm-text-main;
}
</style>
