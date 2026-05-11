<template>
  <div class="page-wrap">
    <h1 class="page-title">平台权限与用户</h1>
    <p class="page-sub">
      仅<strong>平台超级管理员</strong>可访问。此处可查看系统权限说明，并为用户配置<strong>平台角色</strong>（是否具备全平台管理能力）。
      项目内角色请在各项目的「邀请成员」中由超级管理员或项目管理员维护。
    </p>

    <el-skeleton v-if="catalogLoading" :rows="6" animated />
    <template v-else-if="catalog">
      <AppCard title="权限说明（与后端实现一致）" class="card-block">
        <el-collapse>
          <el-collapse-item
            v-for="pr in catalog.platform_roles"
            :key="pr.code"
            :title="`${pr.label}（${pr.code}）`"
          >
            <ul class="cap-list">
              <li v-for="(c, i) in pr.capabilities" :key="i">{{ c }}</li>
            </ul>
          </el-collapse-item>
          <el-collapse-item title="项目内角色（按项目）">
            <div v-for="jr in catalog.project_roles" :key="jr.code" class="proj-role-block">
              <strong>{{ jr.label }}</strong>（<code>{{ jr.code }}</code>）
              <ul class="cap-list">
                <li v-for="(c, i) in jr.capabilities" :key="i">{{ c }}</li>
              </ul>
            </div>
          </el-collapse-item>
        </el-collapse>
        <el-alert
          v-for="(n, i) in catalog.notes"
          :key="i"
          :title="n"
          type="info"
          :closable="false"
          show-icon
          class="note-alert"
        />
      </AppCard>

      <AppCard title="用户列表 — 平台角色" class="card-block">
        <div class="toolbar-row">
          <el-input
            v-model="keyword"
            clearable
            placeholder="搜索用户名 / 邮箱"
            style="width: 260px"
            @clear="loadUsers"
            @keyup.enter="loadUsers"
          />
          <el-button type="primary" @click="onSearchUsers">查询</el-button>
        </div>
        <el-table v-loading="usersLoading" :data="users" stripe style="width: 100%">
          <el-table-column prop="id" label="ID" width="72" />
          <el-table-column prop="username" label="用户名" width="140" />
          <el-table-column prop="display_name" label="显示名" width="120" />
          <el-table-column prop="email" label="邮箱" min-width="160" />
          <el-table-column label="平台角色" width="200">
            <template #default="{ row }">
              <el-select
                v-model="row.platform_role"
                size="small"
                style="width: 160px"
                @change="(v) => onRoleChange(row, v)"
              >
                <el-option label="超级管理员" value="super_admin" />
                <el-option label="普通用户" value="member" />
              </el-select>
            </template>
          </el-table-column>
          <el-table-column label="启用" width="100">
            <template #default="{ row }">
              <el-switch
                :model-value="row.is_active"
                @change="(v) => onActiveChange(row, v)"
              />
            </template>
          </el-table-column>
          <el-table-column prop="date_joined" label="注册时间" width="170">
            <template #default="{ row }">
              {{ formatDt(row.date_joined) }}
            </template>
          </el-table-column>
        </el-table>
        <div v-if="userTotal > pageSize" class="pager">
          <el-pagination
            v-model:current-page="page"
            :page-size="pageSize"
            layout="prev, pager, next"
            :total="userTotal"
            @current-change="loadUsers"
          />
        </div>
      </AppCard>
    </template>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { ElMessage } from 'element-plus';
import AppCard from '@/components/Common/AppCard.vue';
import * as api from '@/api/services';

const catalog = ref(null);
const catalogLoading = ref(true);

const users = ref([]);
const usersLoading = ref(false);
const keyword = ref('');
const page = ref(1);
const pageSize = 20;
const userTotal = ref(0);

function formatDt(iso) {
  if (!iso) return '';
  return api.formatDateTime(iso);
}

async function loadCatalog() {
  catalogLoading.value = true;
  try {
    catalog.value = await api.fetchAdminPermissionCatalog();
  } catch (e) {
    ElMessage.error(e.message || '加载权限说明失败');
    catalog.value = null;
  } finally {
    catalogLoading.value = false;
  }
}

function onSearchUsers() {
  page.value = 1;
  loadUsers();
}

async function loadUsers() {
  usersLoading.value = true;
  try {
    const data = await api.fetchAdminUsers({
      page: page.value,
      page_size: pageSize,
      search: keyword.value.trim() || undefined,
    });
    users.value = data.results ?? [];
    userTotal.value = data.count ?? 0;
  } catch (e) {
    ElMessage.error(e.message || '加载用户失败');
  } finally {
    usersLoading.value = false;
  }
}

async function onRoleChange(row, newRole) {
  const prev = row.platform_role;
  try {
    await api.patchAdminUserApi(row.id, { platform_role: newRole });
    ElMessage.success('已更新平台角色');
  } catch (e) {
    row.platform_role = prev;
    ElMessage.error(e.message || '更新失败');
  }
}

async function onActiveChange(row, active) {
  const prev = row.is_active;
  row.is_active = active;
  try {
    await api.patchAdminUserApi(row.id, { is_active: active });
    ElMessage.success(active ? '已启用' : '已停用');
  } catch (e) {
    row.is_active = prev;
    ElMessage.error(e.message || '更新失败');
  }
}

onMounted(async () => {
  await loadCatalog();
  if (catalog.value) {
    await loadUsers();
  }
});
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.page-title {
  font-size: 28px;
  font-weight: 600;
  margin: 0 0 8px;
  color: $pm-text-main;
}

.page-sub {
  margin: 0 0 20px;
  font-size: 14px;
  color: $pm-text-sub;
  line-height: 1.6;
  max-width: 900px;
}

.card-block {
  margin-bottom: 20px;
}

.cap-list {
  margin: 0;
  padding-left: 1.2em;
  color: $pm-text-sub;
  font-size: 14px;
  line-height: 1.6;
}

.proj-role-block {
  margin-bottom: 12px;
}

.note-alert {
  margin-top: 12px;
}

.toolbar-row {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.pager {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
