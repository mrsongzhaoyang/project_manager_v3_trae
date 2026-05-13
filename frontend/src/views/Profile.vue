<template>
  <div class="page-wrap">
    <h1 class="page-title">个人中心</h1>
    <p class="page-sub">资料来自 <code>GET/PATCH /api/v1/users/me/</code>；改密为 <code>POST /api/v1/auth/password/change/</code>。</p>

    <el-skeleton v-if="loading" :rows="4" animated />
    <template v-else>
      <AppCard title="基本资料">
        <el-form :model="form" label-width="96px" style="max-width: 520px">
          <el-form-item label="显示姓名">
            <el-input v-model="form.display_name" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="form.email" />
          </el-form-item>
          <el-form-item label="头像 URL">
            <el-input v-model="form.avatar" placeholder="https://…" clearable />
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

      <AppCard title="修改密码" class="card-gap">
        <el-form :model="pwdForm" label-width="96px" style="max-width: 520px">
          <el-form-item label="当前密码">
            <el-input v-model="pwdForm.old_password" type="password" show-password autocomplete="current-password" />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input v-model="pwdForm.new_password" type="password" show-password autocomplete="new-password" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="pwdSaving" @click="savePassword">更新密码</el-button>
          </el-form-item>
        </el-form>
      </AppCard>
    </template>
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
const pwdSaving = ref(false);

const form = reactive({
  display_name: '',
  email: '',
  avatar: '',
  role: '',
  platform_role_label: '',
});

const pwdForm = reactive({
  old_password: '',
  new_password: '',
});

function fillFromUser() {
  const u = auth.user;
  if (!u) return;
  form.display_name = u.displayName || '';
  form.email = u.email || '';
  form.avatar = u.avatar || '';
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
      avatar: form.avatar,
    });
    ElMessage.success('已保存');
    fillFromUser();
  } catch (e) {
    ElMessage.error(e.message || '保存失败');
  } finally {
    saving.value = false;
  }
}

async function savePassword() {
  if (!pwdForm.old_password || !pwdForm.new_password) {
    ElMessage.warning('请填写当前密码与新密码');
    return;
  }
  pwdSaving.value = true;
  try {
    await auth.changePassword(pwdForm.old_password, pwdForm.new_password);
    ElMessage.success('密码已更新');
    pwdForm.old_password = '';
    pwdForm.new_password = '';
  } catch (e) {
    ElMessage.error(e.message || '修改失败');
  } finally {
    pwdSaving.value = false;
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

.card-gap {
  margin-top: 20px;
}
</style>
