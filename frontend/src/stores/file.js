import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import * as api from '@/api/services';

function normalizeFile(f) {
  return {
    id: f.id,
    projectId: f.project_id,
    name: f.original_name,
    sizeLabel: f.size_label || '',
    uploadedAt: api.formatDateTime(f.uploaded_at),
    category: f.category_name || '—',
    categoryId: f.category_id,
    mimeType: f.mime_type || '',
    taskId: f.task_id ?? null,
  };
}

export const useFileStore = defineStore('file', () => {
  const files = ref([]);
  const categories = ref([]);
  const selectedProjectId = ref(null);
  const selectedCategoryId = ref(null);
  const loading = ref(false);

  /** 列表已由接口按 category_id 筛选；此处直接暴露 */
  const filtered = computed(() => files.value);

  async function fetchCategories() {
    const rows = await api.fetchFileCategories();
    categories.value = Array.isArray(rows) ? rows : [];
  }

  async function fetchFiles(projectId) {
    if (projectId == null || projectId === '') {
      files.value = [];
      return;
    }
    loading.value = true;
    try {
      const params = {};
      if (selectedCategoryId.value != null && selectedCategoryId.value !== '') {
        params.category_id = selectedCategoryId.value;
      }
      const data = await api.fetchProjectFiles(projectId, params);
      const rows = data.results ?? [];
      files.value = rows.map(normalizeFile);
    } finally {
      loading.value = false;
    }
  }

  async function removeFile(id) {
    await api.deleteFileApi(id);
    files.value = files.value.filter((f) => Number(f.id) !== Number(id));
  }

  return {
    files,
    categories,
    selectedProjectId,
    selectedCategoryId,
    loading,
    filtered,
    fetchCategories,
    fetchFiles,
    removeFile,
  };
});
