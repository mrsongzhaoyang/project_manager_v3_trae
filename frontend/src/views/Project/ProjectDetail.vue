<template>
  <div class="page-wrap">
    <el-page-header @back="$router.push('/projects')">
      <template #content>
        <span class="page-title-inline">{{ project?.name || '项目详情' }}</span>
      </template>
    </el-page-header>

    <el-skeleton v-if="loading" :rows="4" animated class="detail-card" />
    <p v-else-if="!project" class="page-sub">未找到该项目。</p>

    <template v-else>
      <AppCard class="detail-card" :title="'概览'">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="状态">{{ project.statusLabel }}</el-descriptions-item>
          <el-descriptions-item label="成员数">{{ project.memberCount }}</el-descriptions-item>
          <el-descriptions-item label="我在本项目">
            {{ myRoleLabel }}
          </el-descriptions-item>
          <el-descriptions-item label="项目 ID">{{ project.id }}</el-descriptions-item>
          <el-descriptions-item label="成员" :span="2">
            <template v-if="project.memberNames?.length">
              {{ project.memberNames.join('、') }}
            </template>
            <span v-else class="muted">暂无成员</span>
          </el-descriptions-item>
          <el-descriptions-item label="最近更新">{{ project.updatedAt }}</el-descriptions-item>
          <el-descriptions-item label="描述" :span="2">{{ project.description }}</el-descriptions-item>
        </el-descriptions>
        <div class="detail-actions">
          <el-button type="primary" @click="goTasks">查看任务看板</el-button>
          <el-button @click="$router.push('/files')">文件中心</el-button>
          <template v-if="canManage">
            <el-button @click="openEdit">编辑项目</el-button>
            <el-button type="success" plain @click="openInvite">邀请成员</el-button>
          </template>
        </div>
      </AppCard>

      <AppCard
        v-if="isPlatformSuperAdmin"
        class="detail-card members-card"
        title="成员与角色"
      >
        <p class="members-card__hint">
          仅<strong>平台超级管理员</strong>可在此将成员设为「项目管理员」或「普通成员」；变更后立即生效。
        </p>
        <el-skeleton v-if="membersLoading" :rows="3" animated />
        <el-table v-else :data="membersList" stripe empty-text="暂无成员" class="members-table">
          <el-table-column label="显示名" min-width="120">
            <template #default="{ row }">
              {{ (row.display_name || '').trim() || row.username }}
            </template>
          </el-table-column>
          <el-table-column prop="username" label="登录名" min-width="110" />
          <el-table-column label="项目内角色" min-width="200">
            <template #default="{ row }">
              <el-select
                :model-value="normalizeMemberRole(row.project_role)"
                :disabled="roleSavingUserId === row.user_id"
                placeholder="角色"
                style="width: 100%"
                @change="(val) => onMemberRoleChange(row, val)"
              >
                <el-option label="项目管理员" value="project_admin" />
                <el-option label="普通成员" value="member" />
              </el-select>
            </template>
          </el-table-column>
        </el-table>
      </AppCard>
    </template>

    <el-dialog v-model="editVisible" title="编辑项目" width="520px" destroy-on-close @closed="resetEdit">
      <el-form :model="editForm" label-width="88px">
        <el-form-item label="名称" required>
          <el-input v-model="editForm.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="editForm.description" type="textarea" rows="3" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="editForm.status" style="width: 100%">
            <el-option
              v-for="o in PROJECT_STATUS_OPTIONS"
              :key="o.value"
              :label="o.label"
              :value="o.value"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="editSaving" @click="submitEdit">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="inviteVisible"
      title="邀请成员加入本项目"
      width="520px"
      destroy-on-close
      @opened="onInviteDialogOpened"
    >
      <p class="dialog-tip">
        从下方列表<strong>搜索并选择</strong>要邀请的用户（已在本项目的不会出现）。也可在框内直接输入<strong>登录用户名</strong>后邀请。项目管理员邀请的成员默认为普通成员。
      </p>
      <el-form label-width="100px">
        <el-form-item label="选择成员" required>
          <el-select
            v-model="inviteSelectedUsername"
            class="invite-select"
            filterable
            remote
            clearable
            reserve-keyword
            placeholder="输入姓名或用户名搜索"
            :remote-method="remoteInviteSearch"
            :loading="inviteSearchLoading"
          >
            <el-option
              v-for="u in inviteOptions"
              :key="u.username"
              :label="formatCandidateLabel(u)"
              :value="u.username"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="inviteVisible = false">取消</el-button>
        <el-button type="primary" :loading="inviteLoading" @click="submitInvite">加入项目</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import AppCard from '@/components/Common/AppCard.vue';
import * as api from '@/api/services';
import { useAuthStore } from '@/stores/auth';
import { useProjectStore } from '@/stores/project';
import { useTaskStore } from '@/stores/task';
import { PROJECT_STATUS_OPTIONS } from '@/utils/labels';
import { canManageProject } from '@/utils/projectRbac';

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const projectStore = useProjectStore();
const taskStore = useTaskStore();

const project = ref(null);
const loading = ref(true);

const membersList = ref([]);
const membersLoading = ref(false);
const roleSavingUserId = ref(null);

const isPlatformSuperAdmin = computed(() => Boolean(auth.user?.isSuperAdmin));

const canManage = computed(() => canManageProject(project.value, auth.user));

const myRoleLabel = computed(() => {
  const r = project.value?.myProjectRole;
  if (r === 'super_admin') return '超级管理员（全平台）';
  if (r === 'project_admin') return '项目管理员';
  if (r === 'member') return '普通成员';
  return '—';
});

const editVisible = ref(false);
const editSaving = ref(false);
const editForm = reactive({ name: '', description: '', status: 'planning' });

const inviteVisible = ref(false);
const inviteLoading = ref(false);
const inviteSelectedUsername = ref('');
const inviteOptions = ref([]);
const inviteSearchLoading = ref(false);
let inviteSearchTimer = null;

function formatCandidateLabel(u) {
  const dn = (u.display_name || '').trim();
  if (dn) return `${dn}（${u.username}）`;
  return u.username;
}

async function loadInviteCandidates(query) {
  if (!project.value?.id) return;
  inviteSearchLoading.value = true;
  try {
    const data = await api.fetchInviteCandidates(project.value.id, {
      q: (query || '').trim() || undefined,
    });
    inviteOptions.value = data.results || [];
  } catch {
    inviteOptions.value = [];
  } finally {
    inviteSearchLoading.value = false;
  }
}

function remoteInviteSearch(q) {
  if (inviteSearchTimer) clearTimeout(inviteSearchTimer);
  inviteSearchTimer = setTimeout(() => {
    loadInviteCandidates(q);
  }, 280);
}

function onInviteDialogOpened() {
  inviteSelectedUsername.value = '';
  inviteOptions.value = [];
  loadInviteCandidates('');
}

function openInvite() {
  inviteVisible.value = true;
}

function normalizeMemberRole(role) {
  return role === 'project_admin' ? 'project_admin' : 'member';
}

async function loadMembers() {
  if (!project.value?.id || !isPlatformSuperAdmin.value) {
    membersList.value = [];
    return;
  }
  membersLoading.value = true;
  try {
    membersList.value = await api.fetchProjectMembers(project.value.id);
  } catch (e) {
    membersList.value = [];
    ElMessage.error(e.message || '加载成员列表失败');
  } finally {
    membersLoading.value = false;
  }
}

async function onMemberRoleChange(row, newRole) {
  const prev = normalizeMemberRole(row.project_role);
  if (!project.value?.id || !row.username || newRole === prev) return;
  roleSavingUserId.value = row.user_id;
  try {
    await projectStore.inviteMember(project.value.id, {
      username: row.username,
      project_role: newRole,
    });
    ElMessage.success('角色已更新');
    await loadMembers();
    project.value = await projectStore.fetchDetail(project.value.id);
    await projectStore.fetchProjects();
  } catch (e) {
    ElMessage.error(e.message || '更新失败');
  } finally {
    roleSavingUserId.value = null;
  }
}

async function load() {
  loading.value = true;
  project.value = null;
  membersList.value = [];
  try {
    const id = route.params.id;
    project.value = await projectStore.fetchDetail(id);
    await loadMembers();
  } catch (e) {
    ElMessage.error(e.message || '加载失败');
  } finally {
    loading.value = false;
  }
}

function openEdit() {
  if (!project.value) return;
  editForm.name = project.value.name;
  editForm.description = project.value.description || '';
  editForm.status = project.value.status || 'planning';
  editVisible.value = true;
}

function resetEdit() {
  editSaving.value = false;
}

async function submitEdit() {
  if (!project.value?.id || !editForm.name.trim()) {
    ElMessage.warning('请填写项目名称');
    return;
  }
  editSaving.value = true;
  try {
    await projectStore.patchProject(project.value.id, {
      name: editForm.name.trim(),
      description: editForm.description || '',
      status: editForm.status,
    });
    project.value = await projectStore.fetchDetail(project.value.id);
    await projectStore.fetchProjects();
    editVisible.value = false;
    ElMessage.success('已保存');
  } catch (e) {
    ElMessage.error(e.message || '保存失败');
  } finally {
    editSaving.value = false;
  }
}

async function submitInvite() {
  const un = (inviteSelectedUsername.value || '').trim();
  if (!project.value?.id || !un) {
    ElMessage.warning('请选择或输入要邀请的用户');
    return;
  }
  inviteLoading.value = true;
  try {
    await projectStore.inviteMember(project.value.id, { username: un });
    ElMessage.success('已加入项目');
    inviteVisible.value = false;
    project.value = await projectStore.fetchDetail(project.value.id);
    await projectStore.fetchProjects();
    if (isPlatformSuperAdmin.value) await loadMembers();
  } catch (e) {
    ElMessage.error(e.message || '邀请失败');
  } finally {
    inviteLoading.value = false;
  }
}

function goTasks() {
  if (project.value?.id != null) {
    taskStore.boardProjectId = project.value.id;
  }
  router.push('/tasks');
}

onMounted(load);
watch(() => route.params.id, load);

watch(
  () => [auth.user?.isSuperAdmin, project.value?.id],
  async () => {
    if (loading.value || !project.value?.id) return;
    if (auth.user?.isSuperAdmin) await loadMembers();
    else membersList.value = [];
  },
);
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.muted {
  color: $pm-text-weak;
}

.dialog-tip {
  margin: 0 0 16px;
  font-size: 13px;
  color: $pm-text-sub;
  line-height: 1.5;
}

.invite-select {
  width: 100%;
}

.page-title-inline {
  font-size: 18px;
  font-weight: 600;
  color: $pm-text-main;
}

.detail-card {
  margin-top: 20px;
}

.detail-actions {
  margin-top: 20px;
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.members-card__hint {
  margin: 0 0 16px;
  font-size: 13px;
  color: $pm-text-sub;
  line-height: 1.5;
}

.members-table {
  width: 100%;
}
</style>