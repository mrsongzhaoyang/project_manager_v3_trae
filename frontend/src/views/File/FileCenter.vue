<template>
  <div class="page-wrap">
    <h1 class="page-title">文件中心</h1>
    <p class="page-sub">分类 <code>GET /api/v1/files/categories/</code>，列表 <code>GET /api/v1/projects/:id/files/</code>。</p>

    <div class="toolbar">
      <el-select
        v-model="fileStore.selectedProjectId"
        style="width: 220px"
        placeholder="选择项目"
        @change="reloadFiles"
      >
        <el-option
          v-for="p in projectStore.list"
          :key="p.id"
          :label="p.name"
          :value="p.id"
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
          <FileList v-else :files="displayFiles" @action="onFileAction" />
        </AppCard>
      </el-col>
    </el-row>

    <el-drawer v-model="previewOpen" title="预览" size="40%">
      <p v-if="previewFile" class="preview-meta">{{ previewFile.name }}</p>
      <el-empty description="可在此接入在线预览" />
    </el-drawer>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { Search, Upload } from '@element-plus/icons-vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import AppCard from '@/components/Common/AppCard.vue';
import FileList from '@/components/File/FileList.vue';
import { useFileStore } from '@/stores/file';
import { useProjectStore } from '@/stores/project';
import * as api from '@/api/services';

const fileStore = useFileStore();
const projectStore = useProjectStore();

const kw = ref('');
const previewOpen = ref(false);
const previewFile = ref(null);
const uploading = ref(false);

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

async function reloadFiles() {
  fileStore.selectedCategoryId = null;
  if (fileStore.selectedProjectId) {
    await fileStore.fetchFiles(fileStore.selectedProjectId);
  }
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
    await api.uploadProjectFile(fileStore.selectedProjectId, fd);
    ElMessage.success('上传成功');
    await fileStore.fetchFiles(fileStore.selectedProjectId);
  } catch (e) {
    ElMessage.error(e.message || '上传失败');
  } finally {
    uploading.value = false;
  }
}

onMounted(async () => {
  await projectStore.fetchProjects();
  await fileStore.fetchCategories();
  if (!fileStore.selectedProjectId && projectStore.list.length) {
    fileStore.selectedProjectId = projectStore.list[0].id;
  }
  if (fileStore.selectedProjectId) {
    await fileStore.fetchFiles(fileStore.selectedProjectId);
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
</style>
