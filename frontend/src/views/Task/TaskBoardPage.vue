<template>
  <div class="page-wrap">
    <div class="toolbar">
      <div>
        <h1 class="page-title">任务管理</h1>
        <p class="page-sub">
          选择项目后可切换<strong>看板</strong>与<strong>甘特</strong>；筛选仍按<strong>负责人</strong>（登录名或显示名模糊）与<strong>截止日期区间</strong>（仅含已填截止日且在区间内的任务）。新建任务须填写开始日与截止日。
        </p>
        <div v-if="taskStore.boardProjectId != null" class="filter-bar">
          <el-input
            v-model="taskStore.boardAssigneeQ"
            clearable
            placeholder="负责人（登录名或显示名）"
            class="filter-bar__input"
          />
          <el-date-picker
            v-model="taskStore.boardDueRange"
            type="daterange"
            unlink-panels
            range-separator="至"
            start-placeholder="截止日起"
            end-placeholder="截止日止"
            value-format="YYYY-MM-DD"
            clearable
            class="filter-bar__dates"
          />
          <el-button @click="resetBoardFilters">重置筛选</el-button>
        </div>
      </div>
      <div class="toolbar__right">
        <el-radio-group
          v-model="boardViewMode"
          size="default"
          :disabled="taskStore.boardProjectId == null"
        >
          <el-radio-button value="board">看板</el-radio-button>
          <el-radio-button value="gantt">甘特图</el-radio-button>
        </el-radio-group>
        <el-select
          v-model="taskStore.boardProjectId"
          placeholder="选择项目"
          style="width: 280px"
          filterable
        >
          <el-option
            v-for="p in projectStore.list"
            :key="p.id"
            :label="p.name"
            :value="p.id"
          />
        </el-select>
        <el-button
          :disabled="taskStore.boardProjectId == null"
          :loading="exportLoading"
          @click="exportTasks"
        >
          导出 CSV
        </el-button>
        <el-button
          v-if="canCreateHere"
          type="primary"
          :disabled="taskStore.boardProjectId == null"
          @click="openCreateTask"
        >
          新建任务
        </el-button>
      </div>
    </div>
    <el-skeleton v-if="taskStore.loading && !taskStore.tasks.length" :rows="4" animated />
    <template v-else>
      <TaskBoard
        v-show="boardViewMode === 'board'"
        ref="taskBoardRef"
        :open-task-id="openTaskId"
        @consumed-open-task="onConsumedOpenTask"
      />
      <TaskGanttChart
        v-show="boardViewMode === 'gantt'"
        :tasks="taskStore.filteredTasks"
        @edit="onGanttEdit"
      />
    </template>

    <el-dialog
      v-model="taskDialogVisible"
      title="新建任务"
      width="520px"
      destroy-on-close
      @opened="onTaskDialogOpened"
    >
      <p class="dialog-tip">负责人须为<strong>当前项目内成员</strong>，并须填写开始日与截止日期。</p>
      <el-form :model="taskForm" label-width="100px">
        <el-form-item label="标题" required>
          <el-input v-model="taskForm.title" placeholder="任务标题" />
        </el-form-item>
        <el-form-item label="负责人" required>
          <el-select
            v-model="taskForm.assignee_id"
            placeholder="选择项目成员"
            filterable
            style="width: 100%"
            :loading="membersLoading"
          >
            <el-option
              v-for="m in memberOptions"
              :key="m.user_id"
              :label="memberOptionLabel(m)"
              :value="m.user_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期" required>
          <el-date-picker
            v-model="taskForm.start_date"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="截止日期" required>
          <el-date-picker
            v-model="taskForm.due_date"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="taskForm.priority" style="width: 100%">
            <el-option label="高" value="high" />
            <el-option label="中" value="medium" />
            <el-option label="低" value="low" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="taskDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="taskSubmitting" @click="submitTask">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import TaskBoard from '@/components/Task/TaskBoard.vue';
import TaskGanttChart from '@/components/Task/TaskGanttChart.vue';
import * as api from '@/api/services';
import { useAuthStore } from '@/stores/auth';
import { useTaskStore } from '@/stores/task';
import { useProjectStore } from '@/stores/project';
import { canWorkOnProject } from '@/utils/projectRbac';

const route = useRoute();
const router = useRouter();
const taskStore = useTaskStore();
const projectStore = useProjectStore();
const auth = useAuthStore();

const boardViewMode = ref('board');
const taskBoardRef = ref(null);
const exportLoading = ref(false);

watch(
  () => ({
    pid: taskStore.boardProjectId,
    aq: taskStore.boardAssigneeQ,
    df: taskStore.boardDueRange?.[0],
    dt: taskStore.boardDueRange?.[1],
  }),
  ({ pid }) => {
    if (pid != null && pid !== '') {
      taskStore.fetchBoard(pid);
    } else {
      taskStore.fetchBoard('');
    }
  },
  { immediate: true, deep: true },
);

const openTaskId = computed(() => {
  const v = route.query.open_task;
  if (v == null || v === '') return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
});

function onConsumedOpenTask() {
  if (route.query.open_task == null) return;
  const q = { ...route.query };
  delete q.open_task;
  router.replace({ path: route.path, query: q });
}

watch(
  () => route.query.project_id,
  (pid) => {
    if (pid == null || pid === '') return;
    const n = Number(pid);
    if (Number.isFinite(n)) taskStore.boardProjectId = n;
  },
  { immediate: true },
);

const currentProject = computed(() => {
  const id = taskStore.boardProjectId;
  if (id == null) return null;
  return projectStore.list.find((p) => Number(p.id) === Number(id)) || null;
});

const canCreateHere = computed(() => canWorkOnProject(currentProject.value, auth.user));

function onGanttEdit(task) {
  taskBoardRef.value?.openEdit(task);
}

async function exportTasks() {
  const pid = taskStore.boardProjectId;
  if (pid == null) return;
  exportLoading.value = true;
  try {
    await api.exportTasksCsv(pid, taskStore.boardRequestParams());
    ElMessage.success('已开始下载');
  } catch (e) {
    ElMessage.error(e.message || '导出失败');
  } finally {
    exportLoading.value = false;
  }
}

function resetBoardFilters() {
  taskStore.clearBoardFilters();
}

const taskDialogVisible = ref(false);
const taskSubmitting = ref(false);
const membersLoading = ref(false);
const memberOptions = ref([]);

const taskForm = reactive({
  title: '',
  priority: 'medium',
  assignee_id: null,
  start_date: '',
  due_date: '',
});

function memberOptionLabel(m) {
  const dn = (m.display_name || '').trim();
  if (dn) return `${dn}（${m.username}）`;
  return m.username || String(m.user_id);
}

async function onTaskDialogOpened() {
  const pid = taskStore.boardProjectId;
  memberOptions.value = [];
  taskForm.assignee_id = null;
  taskForm.start_date = '';
  taskForm.due_date = '';
  if (pid == null) return;
  membersLoading.value = true;
  try {
    memberOptions.value = await api.fetchProjectMembers(pid);
    const me = auth.user?.id;
    const self = memberOptions.value.find((m) => Number(m.user_id) === Number(me));
    if (self) taskForm.assignee_id = self.user_id;
  } catch {
    memberOptions.value = [];
  } finally {
    membersLoading.value = false;
  }
}

function openCreateTask() {
  taskForm.title = '';
  taskForm.priority = 'medium';
  taskForm.assignee_id = null;
  taskForm.start_date = '';
  taskForm.due_date = '';
  taskDialogVisible.value = true;
}

async function submitTask() {
  if (!taskForm.title.trim()) {
    ElMessage.warning('请填写标题');
    return;
  }
  if (taskForm.assignee_id == null) {
    ElMessage.warning('请选择负责人（须为本项目成员）');
    return;
  }
  if (!taskForm.start_date) {
    ElMessage.warning('请选择开始日期');
    return;
  }
  if (!taskForm.due_date) {
    ElMessage.warning('请选择截止日期');
    return;
  }
  const pid = taskStore.boardProjectId;
  if (pid == null) return;
  taskSubmitting.value = true;
  try {
    await taskStore.createTask({
      project_id: pid,
      title: taskForm.title.trim(),
      status: 'todo',
      priority: taskForm.priority,
      assignee_id: taskForm.assignee_id,
      start_date: taskForm.start_date,
      due_date: taskForm.due_date,
    });
    taskDialogVisible.value = false;
    ElMessage.success('已创建');
  } catch (e) {
    ElMessage.error(e.message || '创建失败');
  } finally {
    taskSubmitting.value = false;
  }
}

onMounted(async () => {
  await projectStore.fetchProjects();
  if (taskStore.boardProjectId == null && projectStore.list.length) {
    taskStore.boardProjectId = projectStore.list[0].id;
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

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 20px;
}

.toolbar__right {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}

.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-top: 12px;
}

.filter-bar__input {
  width: 220px;
  max-width: 100%;
}

.filter-bar__dates {
  width: 280px;
  max-width: 100%;
}

.dialog-tip {
  margin: 0 0 16px;
  font-size: 13px;
  color: $pm-text-sub;
  line-height: 1.5;
}
</style>
