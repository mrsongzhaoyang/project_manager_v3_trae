<template>
  <div class="page-wrap">
    <h1 class="page-title">文件中心</h1>
    <p class="page-sub">分类 <code>GET /api/v1/files/categories/</code>，列表 <code>GET /api/v1/projects/:id/files/</code>。</p>

    <div class="toolbar">
      <el-select
        v-model="fileStore.selectedProjectId"
        style="width: 220px"
        placeholder="选择项目"
        @change="onProjectChange"
      >
        <el-option
          v-for="p in projectStore.list"
          :key="p.id"
          :label="p.name"
          :value="p.id"
        />
      </el-select>
      <el-select
        v-model="uploadTaskId"
        clearable
        filterable
        placeholder="关联任务（可选）"
        style="width: 240px"
        :disabled="!fileStore.selectedProjectId"
        :loading="tasksLoading"
      >
        <el-option
          v-for="t in taskOptions"
          :key="t.id"
          :label="t.label"
          :value="t.id"
        />
      </el-select>
      <el-upload
        :show-file-list="false"
        :disabled="!fileStore.selectedProjectId || uploading"
        :http-request="onUpload"
      >
        <el-button type="primary" :loading="uploading">
          <el-icon class="el-icon--left"><Upload /></el-icon>
          上传
        </el-button>
      </el-upload>
      <el-input
        v-model="kw"
        clearable
        placeholder="搜索文件名"
        style="width: 260px"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
    </div>

    <el-row :gutter="16">
      <el-col :xs="24" :md="7">
        <AppCard title="分类">
          <el-tree
            :data="treeData"
            default-expand-all
            highlight-current
            @node-click="onTreeClick"
          />
        </AppCard>
      </el-col>
      <el-col :xs="24" :md="17">
        <AppCard title="文件列表">
          <el-skeleton v-if="fileStore.loading" :rows="3" animated />
          <FileList
            v-else
            :files="displayFiles"
            :highlight-id="highlightFileId"
            @action="onFileAction"
          />
        </AppCard>
      </el-col>
    </el-row>

    <el-drawer v-model="previewOpen" title="预览" size="46%" destroy-on-close @closed="onPreviewClosed">
      <p v-if="previewFile" class="preview-meta">{{ previewFile.name }}</p>
      <el-skeleton v-if="previewLoading" :rows="6" animated />
      <template v-else-if="previewFile">
        <div v-if="previewKind === 'image'" class="preview-frame-wrap">
          <img :src="previewObjectUrl" alt="" class="preview-img" />
        </div>
        <iframe
          v-else-if="previewKind === 'pdf'"
          :src="previewObjectUrl"
          title="PDF 预览"
          class="preview-iframe"
        />
        <el-empty v-else description="该类型不支持在线预览，请使用下载查看。" />
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { Search, Upload } from '@element-plus/icons-vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import AppCard from '@/components/Common/AppCard.vue';
import FileList from '@/components/File/FileList.vue';
import { useFileStore } from '@/stores/file';
import { useProjectStore } from '@/stores/project';
import * as api from '@/api/services';

const fileStore = useFileStore();
const projectStore = useProjectStore();
const route = useRoute();

const kw = ref('');
const previewOpen = ref(false);
const previewFile = ref(null);
const previewLoading = ref(false);
const previewObjectUrl = ref('');
const previewKind = ref('');
const uploading = ref(false);
const uploadTaskId = ref(null);
const taskOptions = ref([]);
const tasksLoading = ref(false);

const highlightFileId = computed(() => {
  const v = route.query.file_id;
  if (v == null || v === '') return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
});

const treeData = computed(() => [
  {
    label: '全部文件',
    id: 'root',
    children: (fileStore.categories || []).map((c) => ({
      label: c.name,
      id: c.id,
      isCategory: true,
    })),
  },
]);

const displayFiles = computed(() => {
  const base = fileStore.filtered;
  const k = kw.value.trim();
  if (!k) return base;
  return base.filter((f) => f.name.includes(k));
});

function previewMimeKind(mime) {
  const m = (mime || '').toLowerCase();
  if (m.startsWith('image/')) return 'image';
  if (m === 'application/pdf') return 'pdf';
  return 'other';
}

function revokePreviewUrl() {
  if (previewObjectUrl.value) {
    URL.revokeObjectURL(previewObjectUrl.value);
    previewObjectUrl.value = '';
  }
}

function onPreviewClosed() {
  revokePreviewUrl();
  previewKind.value = '';
  previewFile.value = null;
}

async function loadTaskOptions(projectId) {
  uploadTaskId.value = null;
  taskOptions.value = [];
  if (projectId == null || projectId === '') return;
  tasksLoading.value = true;
  try {
    const data = await api.fetchTaskBoard(projectId);
    const flat = [];
    for (const col of data.columns || []) {
      for (const t of col.tasks || []) {
        flat.push({
          id: t.id,
          label: `${t.title}（#${t.id}）`,
        });
      }
    }
    taskOptions.value = flat;
  } catch {
    taskOptions.value = [];
  } finally {
    tasksLoading.value = false;
  }
}

async function reloadFiles() {
  fileStore.selectedCategoryId = null;
  if (fileStore.selectedProjectId) {
    await fileStore.fetchFiles(fileStore.selectedProjectId);
  }
}

async function onProjectChange() {
  await reloadFiles();
  await loadTaskOptions(fileStore.selectedProjectId);
}

function onTreeClick(node) {
  if (!node) return;
  if (node.id === 'root' || !node.isCategory) {
    fileStore.selectedCategoryId = null;
  } else {
    fileStore.selectedCategoryId = node.id;
  }
  if (fileStore.selectedProjectId) {
    fileStore.fetchFiles(fileStore.selectedProjectId);
  }
}

async function onFileAction({ type, file }) {
  if (type === 'preview') {
    previewFile.value = file;
    previewOpen.value = true;
    previewLoading.value = true;
    revokePreviewUrl();
    previewKind.value = previewMimeKind(file.mimeType);
    try {
      const blob = await api.fetchFileBlob(file.id);
      const effMime = file.mimeType || blob.type || '';
      const kind = previewMimeKind(effMime);
      previewKind.value = kind;
      if (kind === 'image' || kind === 'pdf') {
        previewObjectUrl.value = URL.createObjectURL(blob);
      }
    } catch (e) {
      ElMessage.error(e.message || '加载预览失败');
      previewOpen.value = false;
    } finally {
      previewLoading.value = false;
    }
    return;
  }
  if (type === 'download') {
    try {
      await api.downloadFileById(file.id, file.name);
    } catch (e) {
      ElMessage.error(e.message || '下载失败');
    }
    return;
  }
  if (type === 'delete') {
    ElMessageBox.confirm(`确定删除「${file.name}」？`, '提示', { type: 'warning' })
      .then(async () => {
        await fileStore.removeFile(file.id);
        ElMessage.success('已删除');
      })
      .catch(() => {});
  }
}

async function onUpload({ file }) {
  if (!fileStore.selectedProjectId) {
    ElMessage.warning('请先选择项目');
    return;
  }
  uploading.value = true;
  try {
    const fd = new FormData();
    fd.append('file', file);
    if (fileStore.selectedCategoryId) {
      fd.append('category_id', String(fileStore.selectedCategoryId));
    }
    if (uploadTaskId.value != null && uploadTaskId.value !== '') {
      fd.append('task_id', String(uploadTaskId.value));
    }
    await api.uploadProjectFile(fileStore.selectedProjectId, fd);
    ElMessage.success('上传成功');
    await fileStore.fetchFiles(fileStore.selectedProjectId);
  } catch (e) {
    ElMessage.error(e.message || '上传失败');
  } finally {
    uploading.value = false;
  }
}

watch(
  () => route.query.project_id,
  async (pid) => {
    if (pid == null || pid === '') return;
    const n = Number(pid);
    if (!Number.isFinite(n)) return;
    if (Number(n) !== Number(fileStore.selectedProjectId)) {
      fileStore.selectedProjectId = n;
      await fileStore.fetchFiles(n);
      await loadTaskOptions(n);
    }
  },
  { immediate: true },
);

onMounted(async () => {
  await projectStore.fetchProjects();
  await fileStore.fetchCategories();
  if (!fileStore.selectedProjectId && projectStore.list.length) {
    fileStore.selectedProjectId = projectStore.list[0].id;
  }
  if (fileStore.selectedProjectId) {
    await fileStore.fetchFiles(fileStore.selectedProjectId);
    await loadTaskOptions(fileStore.selectedProjectId);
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
  gap: 12px;
  align-items: center;
  margin-bottom: 16px;
}

.preview-meta {
  margin-top: 0;
  color: $pm-text-sub;
}

.preview-frame-wrap {
  display: flex;
  justify-content: center;
  align-items: flex-start;
}

.preview-img {
  max-width: 100%;
  max-height: min(72vh, 640px);
  object-fit: contain;
  border-radius: $pm-radius;
}

.preview-iframe {
  width: 100%;
  min-height: min(72vh, 640px);
  border: none;
  border-radius: $pm-radius;
  background: rgba(30, 50, 90, 0.04);
}
</style>
