import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import * as api from '@/api/services';
import { TASK_PRIORITY_LABEL } from '@/utils/labels';

export const taskColumns = [
  { key: 'todo', title: '待处理' },
  { key: 'doing', title: '进行中' },
  { key: 'done', title: '已完成' },
  { key: 'closed', title: '已关闭' },
];

function normalizeTask(t) {
  return {
    id: t.id,
    projectId: t.project_id,
    title: t.title,
    description: t.description || '',
    status: t.status,
    priority: TASK_PRIORITY_LABEL[t.priority] || t.priority,
    priorityValue: t.priority,
    assignee: t.assignee_name || '—',
    assigneeId: t.assignee_id ?? null,
    dueDate: api.formatDateOnly(t.due_date) || '—',
    dueRaw: t.due_date ? String(t.due_date).slice(0, 10) : '',
    comments: t.comments_count ?? 0,
    attachments: t.attachments_count ?? 0,
  };
}

export const useTaskStore = defineStore('task', () => {
  const tasks = ref([]);
  const boardProjectId = ref(null);
  const loading = ref(false);

  const filteredTasks = computed(() =>
    tasks.value.filter((t) => Number(t.projectId) === Number(boardProjectId.value)),
  );

  function tasksByStatus(status) {
    return filteredTasks.value.filter((t) => t.status === status);
  }

  async function fetchBoard(projectId) {
    if (projectId == null || projectId === '') {
      tasks.value = [];
      return;
    }
    loading.value = true;
    try {
      const data = await api.fetchTaskBoard(projectId);
      const flat = [];
      for (const col of data.columns || []) {
        for (const t of col.tasks || []) {
          flat.push(normalizeTask(t));
        }
      }
      tasks.value = flat;
    } finally {
      loading.value = false;
    }
  }

  async function moveTask(taskId, newStatus) {
    const id = Number(taskId);
    await api.patchTaskApi(id, { status: newStatus });
    const t = tasks.value.find((x) => Number(x.id) === id);
    if (t) t.status = newStatus;
  }

  async function createTask(payload) {
    await api.createTaskApi(payload);
    if (payload.project_id != null) {
      await fetchBoard(payload.project_id);
    }
  }

  async function refreshBoard() {
    if (boardProjectId.value != null && boardProjectId.value !== '') {
      await fetchBoard(boardProjectId.value);
    }
  }

  return {
    tasks,
    boardProjectId,
    loading,
    filteredTasks,
    tasksByStatus,
    fetchBoard,
    moveTask,
    createTask,
    refreshBoard,
  };
});
