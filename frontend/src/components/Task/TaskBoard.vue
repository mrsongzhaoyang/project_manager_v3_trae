<template>
  <div class="task-board">
    <div
      v-for="col in taskColumns"
      :key="col.key"
      class="task-board__col"
      @dragover.prevent
      @drop="onDrop(col.key, $event)"
    >
      <header class="task-board__col-head">
        <span class="task-board__col-title">{{ col.title }}</span>
        <span class="task-board__col-badge">{{ taskStore.tasksByStatus(col.key).length }}</span>
      </header>
      <div class="task-board__col-body">
        <TaskCard
          v-for="t in taskStore.tasksByStatus(col.key)"
          :key="t.id"
          :task="t"
          @edit="openEdit"
        />
        <p v-if="taskStore.tasksByStatus(col.key).length === 0" class="task-board__empty">
          暂无任务
        </p>
      </div>
    </div>

    <TaskEditDrawer
      v-model="editVisible"
      :task="editTask"
      :project-id="taskStore.boardProjectId"
      @saved="onEditSaved"
      @deleted="onEditDeleted"
    />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import { ElMessage } from 'element-plus';
import { useTaskStore, taskColumns } from '@/stores/task';
import { TASK_PRIORITY_LABEL } from '@/utils/labels';
import * as api from '@/api/services';
import TaskCard from './TaskCard.vue';
import TaskEditDrawer from './TaskEditDrawer.vue';

const props = defineProps({
  /** 从路由带入时打开对应任务编辑抽屉 */
  openTaskId: { type: [Number, String], default: null },
});

const emit = defineEmits(['consumed-open-task']);

const taskStore = useTaskStore();

const editVisible = ref(false);
const editTask = ref(null);

function mapDetailToBoardTask(raw) {
  return {
    id: raw.id,
    projectId: raw.project_id,
    title: raw.title,
    description: raw.description || '',
    status: raw.status,
    priority: TASK_PRIORITY_LABEL[raw.priority] || raw.priority,
    priorityValue: raw.priority,
    assignee: raw.assignee_name || '—',
    assigneeId: raw.assignee_id ?? null,
    dueDate: api.formatDateOnly(raw.due_date) || '—',
    dueRaw: raw.due_date ? String(raw.due_date).slice(0, 10) : '',
    comments: raw.comments_count ?? 0,
    attachments: raw.attachments_count ?? 0,
  };
}

function openEdit(task) {
  editTask.value = task;
  editVisible.value = true;
}

async function onEditSaved() {
  await taskStore.refreshBoard();
}

async function onEditDeleted() {
  editVisible.value = false;
  editTask.value = null;
  await taskStore.refreshBoard();
}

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

watch(
  () => ({
    open: props.openTaskId,
    pid: taskStore.boardProjectId,
    loading: taskStore.loading,
  }),
  async ({ open, pid, loading }) => {
    if (open == null || open === '' || pid == null || pid === '' || loading) return;
    const tid = Number(open);
    if (!Number.isFinite(tid)) return;
    let task = taskStore.tasks.find((t) => Number(t.id) === tid);
    if (!task) {
      try {
        const raw = await api.fetchTaskDetail(tid);
        if (Number(raw.project_id) !== Number(pid)) {
          ElMessage.warning('该任务不属于当前所选项目');
          emit('consumed-open-task');
          return;
        }
        task = mapDetailToBoardTask(raw);
      } catch (e) {
        ElMessage.error(e.message || '无法打开任务');
        emit('consumed-open-task');
        return;
      }
    }
    openEdit(task);
    emit('consumed-open-task');
  },
  { immediate: true },
);

async function onDrop(status, e) {
  const id = e.dataTransfer.getData('text/task-id');
  if (!id) return;
  try {
    await taskStore.moveTask(id, status);
  } catch (err) {
    ElMessage.error(err.message || '更新任务状态失败');
  }
}
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.task-board {
  display: flex;
  gap: 18px;
  overflow-x: auto;
  padding: 4px 4px 12px;
  min-height: 320px;
}

.task-board__col {
  flex: 0 0 292px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.72) 0%, rgba(255, 255, 255, 0.42) 100%);
  border-radius: $pm-radius-lg;
  border: 1px solid rgba(255, 255, 255, 0.85);
  box-shadow:
    0 0 0 1px rgba(255, 255, 255, 0.9) inset,
    0 12px 36px rgba(30, 50, 90, 0.08);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  padding: 14px 12px 12px;
  align-self: flex-start;
}

.task-board__col-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
  padding: 0 4px 10px;
  border-bottom: 1px solid rgba(30, 50, 90, 0.08);
}

.task-board__col-title {
  font-weight: 600;
  font-size: 14px;
  color: $pm-text-main;
  letter-spacing: 0.02em;
}

.task-board__col-badge {
  min-width: 22px;
  height: 22px;
  padding: 0 7px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  color: rgba(30, 50, 90, 0.95);
  background: rgba(59, 91, 219, 0.12);
  border-radius: 999px;
}

.task-board__col-body {
  min-height: 120px;
}

.task-board__empty {
  margin: 0;
  padding: 28px 8px;
  text-align: center;
  font-size: 13px;
  color: $pm-text-weak;
  background: rgba(255, 255, 255, 0.55);
  border-radius: $pm-radius;
}
</style>
