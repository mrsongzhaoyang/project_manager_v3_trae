import { defineStore } from 'pinia';
import { ref } from 'vue';
import * as api from '@/api/services';
import { LOG_TYPE_LABEL } from '@/utils/labels';

function normalizeLog(row) {
  return {
    id: row.id,
    actor: row.actor_name || row.actor_name_snapshot || '—',
    action: row.action,
    time: api.formatDateTime(row.occurred_at),
    type: LOG_TYPE_LABEL[row.log_type] || row.log_type,
  };
}

export const useLogStore = defineStore('log', () => {
  const items = ref([]);
  const projectId = ref('');
  const keyword = ref('');
  const loading = ref(false);

  async function fetchLogs() {
    loading.value = true;
    try {
      const params = { page_size: 100 };
      if (projectId.value) params.project_id = projectId.value;
      if (keyword.value.trim()) params.keyword = keyword.value.trim();
      const data = await api.fetchActivityLogs(params);
      const rows = data.results ?? [];
      items.value = rows.map(normalizeLog);
    } finally {
      loading.value = false;
    }
  }

  return { items, projectId, keyword, loading, fetchLogs };
});
