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
    />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import { ElMessage } from 'element-plus';
import { useTaskStore, taskColumns } from '@/stores/task';
import TaskCard from './TaskCard.vue';
import TaskEditDrawer from './TaskEditDrawer.vue';

const taskStore = useTaskStore();

const editVisible = ref(false);
const editTask = ref(null);

function openEdit(task) {
  editTask.value = task;
  editVisible.value = true;
}

async function onEditSaved() {
  await taskStore.refreshBoard();
}

watch(
  () => taskStore.boardProjectId,
  (id) => {
    if (id != null && id !== '') {
      taskStore.fetchBoard(id);
    }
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
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
  border-radius: $pm-radius-lg;
  border: 1px solid rgba(148, 163, 184, 0.35);
  box-shadow: $pm-shadow-sm;
  padding: 14px 12px 12px;
  align-self: flex-start;
}

.task-board__col-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
  padding: 0 4px 10px;
  border-bottom: 1px solid rgba(226, 232, 240, 0.95);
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
  color: $pm-primary-dark;
  background: rgba(59, 130, 246, 0.12);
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
  background: rgba(241, 245, 249, 0.6);
  border-radius: $pm-radius;
}
</style>
