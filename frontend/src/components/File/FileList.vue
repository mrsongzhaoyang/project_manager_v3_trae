<template>
  <div class="file-list">
    <div
      v-for="f in files"
      :key="f.id"
      :class="['file-row', { 'file-row--hl': highlightId != null && Number(f.id) === Number(highlightId) }]"
    >
      <div class="file-row__icon">
        <el-icon><Document /></el-icon>
      </div>
      <div class="file-row__main">
        <div class="file-row__name">{{ f.name }}</div>
        <div class="file-row__sub">
          {{ f.sizeLabel }} · 上传于 {{ f.uploadedAt }} · {{ f.category }}
        </div>
      </div>
      <div class="file-row__actions">
        <el-button text type="primary" @click="$emit('action', { type: 'preview', file: f })">
          预览
        </el-button>
        <el-button text type="primary" @click="$emit('action', { type: 'download', file: f })">
          下载
        </el-button>
        <el-button text type="danger" @click="$emit('action', { type: 'delete', file: f })">
          删除
        </el-button>
      </div>
    </div>
    <el-empty v-if="!files.length" description="暂无文件（演示）" />
  </div>
</template>

<script setup>
import { Document } from '@element-plus/icons-vue';

defineProps({
  files: { type: Array, default: () => [] },
  highlightId: { type: [Number, String], default: null },
});
defineEmits(['action']);
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.file-list {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.file-row {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 4px;
  border-radius: $pm-radius;
  border-bottom: 1px solid $pm-border;
  transition: background 0.15s ease-out;

  &:hover {
    background: $pm-bg-sub;
  }
}

.file-row--hl {
  background: rgba(59, 91, 219, 0.1) !important;
  box-shadow: inset 0 0 0 1px rgba(59, 91, 219, 0.25);
}

.file-row__icon {
  width: 40px;
  height: 40px;
  border-radius: $pm-radius-sm;
  background: #fff;
  border: 1px solid $pm-border;
  display: flex;
  align-items: center;
  justify-content: center;
  color: $pm-primary-dark;
}

.file-row__main {
  flex: 1;
  min-width: 0;
}

.file-row__name {
  font-size: 14px;
  font-weight: 500;
  color: $pm-text-main;
}

.file-row__sub {
  margin-top: 4px;
  font-size: 13px;
  color: $pm-text-sub;
}

.file-row__actions {
  flex-shrink: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  justify-content: flex-end;
}
</style>
