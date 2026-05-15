<template>
  <div class="page-wrap">
    <div class="toolbar">
      <div>
        <h1 class="page-title">项目管理</h1>
        <p class="page-sub">数据来自 <code>GET/POST /api/v1/projects/</code>。</p>
      </div>
      <div class="toolbar__actions">
        <el-input
          v-model="keyword"
          clearable
          placeholder="搜索项目名称"
          class="toolbar__search"
          @clear="onSearch"
          @keyup.enter="onSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button v-if="auth.user?.isSuperAdmin" type="primary" @click="openCreate">
          新建项目
        </el-button>
      </div>
    </div>

    <el-skeleton v-if="projectStore.loading" :rows="4" animated />
    <el-row v-else :gutter="16">
      <el-col
        v-for="p in projectStore.list"
        :key="p.id"
        :xs="24"
        :sm="12"
        :lg="8"
      >
        <router-link :to="`/projects/${p.id}`" class="proj-link">
          <AppCard :class="['proj-card', `proj-card--${p.status}`]">
            <div class="proj-card__accent" aria-hidden="true" />
            <div class="proj-card__head">
              <div class="proj-card__icon-wrap" aria-hidden="true">
                <el-icon class="proj-card__folder"><Folder /></el-icon>
              </div>
              <div class="proj-card__head-text">
                <h3 class="proj-card__title">{{ p.name }}</h3>
                <el-tag size="small" class="proj-card__status-tag" effect="dark">{{ p.statusLabel }}</el-tag>
              </div>
            </div>
            <p class="proj-card__desc">{{ p.description || '暂无项目描述' }}</p>
            <div class="proj-card__foot">
              <div class="proj-card__members-block">
                <span class="proj-card__count">
                  <el-icon><User /></el-icon> {{ p.memberCount }} 人
                </span>
                <p v-if="p.memberNames.length" class="proj-card__member-names">
                  {{ p.memberNames.join('、') }}
                </p>
              </div>
              <span class="proj-card__updated">更新 {{ p.updatedAt }}</span>
            </div>
          </AppCard>
        </router-link>
      </el-col>
    </el-row>
    <el-empty v-if="!projectStore.loading && !projectStore.list.length" description="暂无项目" />

    <el-dialog v-model="dialogVisible" title="新建项目" width="520px" destroy-on-close>
      <el-form :model="form" label-width="88px">
        <el-form-item label="名称" required>
          <el-input v-model="form.name" placeholder="项目名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" rows="3" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status" style="width: 100%">
            <el-option
              v-for="o in PROJECT_STATUS_OPTIONS"
              :key="o.value"
              :label="o.label"
              :value="o.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="项目管理员" required>
          <el-select
            v-model="form.project_admin_username"
            filterable
            allow-create
            default-first-option
            placeholder="选择用户或输入登录名 / 唯一显示名"
            style="width: 100%"
            :loading="adminUsersLoading"
          >
            <el-option
              v-for="u in adminUserOptions"
              :key="u.id"
              :label="adminUserLabel(u)"
              :value="u.username"
            />
          </el-select>
          <div class="form-hint">与邀请成员一致：可填登录用户名；若显示名在系统内唯一也可填显示名。</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitProject">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue';
import * as api from '@/api/services';
import { Folder, Search, User } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import AppCard from '@/components/Common/AppCard.vue';
import { useAuthStore } from '@/stores/auth';
import { useProjectStore } from '@/stores/project';
import { PROJECT_STATUS_OPTIONS } from '@/utils/labels';

const auth = useAuthStore();
const projectStore = useProjectStore();
const keyword = ref('');
const dialogVisible = ref(false);
const submitting = ref(false);
const adminUserOptions = ref([]);
const adminUsersLoading = ref(false);
const form = reactive({
  name: '',
  description: '',
  status: 'planning',
  project_admin_username: '',
});

onMounted(() => {
  projectStore.fetchProjects();
});

function adminUserLabel(u) {
  const dn = (u.display_name || '').trim();
  if (dn) return `${dn}（${u.username}）`;
  return u.username || String(u.id);
}

async function loadAdminUsers() {
  adminUsersLoading.value = true;
  try {
    const data = await api.fetchAdminUsers({ page_size: 500 });
    const rows = data.results ?? data;
    adminUserOptions.value = Array.isArray(rows) ? rows : [];
  } catch {
    adminUserOptions.value = [];
  } finally {
    adminUsersLoading.value = false;
  }
}

function onSearch() {
  projectStore.fetchProjects({ search: keyword.value.trim() || undefined });
}

function openCreate() {
  form.name = '';
  form.description = '';
  form.status = 'planning';
  form.project_admin_username = '';
  loadAdminUsers();
  dialogVisible.value = true;
}

async function submitProject() {
  if (!form.name.trim()) {
    ElMessage.warning('请填写项目名称');
    return;
  }
  if (!form.project_admin_username || !String(form.project_admin_username).trim()) {
    ElMessage.warning('请选择或填写项目管理员');
    return;
  }
  submitting.value = true;
  try {
    await projectStore.create({ ...form });
    dialogVisible.value = false;
    ElMessage.success('创建成功');
    await projectStore.fetchProjects({ search: keyword.value.trim() || undefined });
  } catch (e) {
    ElMessage.error(e.message || '创建失败');
  } finally {
    submitting.value = false;
  }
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

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 20px;
}

.toolbar__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}

.toolbar__search {
  width: 220px;
}

.proj-link {
  display: block;
  color: inherit;
  margin-bottom: 20px;
  text-decoration: none;
}

.proj-card {
  --proj-accent: #{$pm-primary-light};
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.75) !important;
  background: linear-gradient(
    145deg,
    rgba(255, 255, 255, 0.82) 0%,
    rgba(255, 255, 255, 0.52) 45%,
    rgba(255, 255, 255, 0.38) 100%
  ) !important;
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  box-shadow:
    0 0 0 1px rgba(255, 255, 255, 0.9) inset,
    0 12px 40px rgba(30, 50, 90, 0.1) !important;
  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease,
    border-color 0.2s ease;

  &:hover {
    transform: translateY(-3px);
    box-shadow:
      0 0 0 1px rgba(59, 91, 219, 0.2) inset,
      0 20px 50px rgba(30, 50, 90, 0.12) !important;
    border-color: rgba(59, 91, 219, 0.25) !important;
  }

  &--planning {
    --proj-accent: #{$pm-warning};
  }

  &--active {
    --proj-accent: #{$pm-success};
  }

  &--archived {
    --proj-accent: #{$pm-text-weak};
  }
}

.proj-card__accent {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background: linear-gradient(180deg, var(--proj-accent), rgba(30, 50, 90, 0.25));
  border-radius: 0 2px 2px 0;
}

.proj-card__head {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  margin-bottom: 14px;
  padding-left: 8px;
}

.proj-card__icon-wrap {
  flex-shrink: 0;
  width: 48px;
  height: 48px;
  border-radius: 14px;
  background: linear-gradient(135deg, rgba(59, 91, 219, 0.18), rgba(30, 50, 90, 0.08));
  display: flex;
  align-items: center;
  justify-content: center;
  color: $pm-primary-dark;
}

.proj-card__folder {
  font-size: 24px;
}

.proj-card__head-text {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 10px;
}

.proj-card__title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: $pm-text-main;
  line-height: 1.3;
  letter-spacing: 0.01em;
}

.proj-card__status-tag {
  border: none !important;
  font-weight: 500;
}

.proj-card__desc {
  margin: 0;
  padding-left: 8px;
  font-size: 14px;
  color: $pm-text-sub;
  line-height: 1.55;
  min-height: 44px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.form-hint {
  margin-top: 6px;
  font-size: 12px;
  color: $pm-text-weak;
  line-height: 1.4;
}

.proj-card__foot {
  margin-top: 16px;
  padding: 14px 8px 0 8px;
  border-top: 1px dashed rgba(30, 50, 90, 0.12);
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  font-size: 12px;
  color: $pm-text-weak;

  .proj-card__members-block {
    min-width: 0;
    flex: 1;
  }

  .proj-card__count {
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }

  .proj-card__member-names {
    margin: 6px 0 0;
    font-size: 12px;
    line-height: 1.45;
    color: $pm-text-sub;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .proj-card__updated {
    flex-shrink: 0;
    display: inline-flex;
    align-items: center;
  }
}
</style>
