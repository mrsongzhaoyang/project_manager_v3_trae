<template>
  <div class="page-wrap">
    <h1 class="page-title">活动日志</h1>
    <p class="page-sub">数据来自 <code>GET /api/v1/activity-logs/</code>。</p>
    <p class="page-tip">{{ logVisibilityTip }}</p>

    <div class="toolbar">
      <el-select
        v-model="logStore.projectId"
        clearable
        placeholder="全部项目"
        style="width: 220px"
      >
        <el-option
          v-for="p in projectStore.list"
          :key="p.id"
          :label="p.name"
          :value="p.id"
        />
      </el-select>
      <el-input
        v-model="logStore.keyword"
        clearable
        placeholder="搜索操作人 / 内容 / 类型"
        style="width: 280px"
        @input="scheduleFetch"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      <el-button :loading="exporting" @click="exportCsv">
        <el-icon class="el-icon--left"><Download /></el-icon>
        导出 CSV
      </el-button>
    </div>

    <el-skeleton v-if="logStore.loading" :rows="5" animated />
    <AppCard v-else title="时间轴">
      <ActivityLog :items="logStore.items" />
    </AppCard>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { Search, Download } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import AppCard from '@/components/Common/AppCard.vue';
import ActivityLog from '@/components/Log/ActivityLog.vue';
import { useAuthStore } from '@/stores/auth';
import { useLogStore } from '@/stores/log';
import { useProjectStore } from '@/stores/project';
import * as api from '@/api/services';

const auth = useAuthStore();
const logStore = useLogStore();
const projectStore = useProjectStore();

const logVisibilityTip = computed(() => {
  if (auth.user?.isSuperAdmin) {
    return '当前为平台超级管理员：可查看全平台操作日志。可按下方项目筛选。';
  }
  return '可见范围由后端控制：在所管项目中任「项目管理员」时，可查看这些项目内的全部日志；其余项目仅能看到自己的操作记录。可按项目筛选。';
});
const exporting = ref(false);

let debounceTimer;
function scheduleFetch() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    logStore.fetchLogs();
  }, 400);
}

async function exportCsv() {
  exporting.value = true;
  try {
    const res = await api.exportActivityLogsRequest({
      format: 'csv',
      project_id: logStore.projectId || undefined,
    });
    const blob = new Blob([res.data], { type: 'text/csv;charset=utf-8' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'activity_logs.csv';
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
    ElMessage.success('已开始下载');
  } catch (e) {
    ElMessage.error(e.message || '导出失败');
  } finally {
    exporting.value = false;
  }
}

onMounted(async () => {
  await projectStore.fetchProjects();
  await logStore.fetchLogs();
});

watch(() => logStore.projectId, scheduleFetch);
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
  gap: 12px;
  align-items: center;
  margin-bottom: 16px;
}

.page-tip {
  margin: 0 0 16px;
  padding: 10px 12px;
  font-size: 13px;
  line-height: 1.55;
  color: $pm-text-sub;
  background: rgba(59, 130, 246, 0.06);
  border-radius: 8px;
  border: 1px solid rgba(59, 130, 246, 0.15);
}
</style>
