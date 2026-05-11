<template>
  <div class="comments-panel">
    <el-skeleton v-if="loading" :rows="4" animated />
    <template v-else>
      <ul v-if="items.length" class="comments-list">
        <li v-for="c in items" :key="c.id" class="comments-list__item">
          <div class="comments-list__head">
            <span class="comments-list__author">{{ c.authorName }}</span>
            <span class="comments-list__time">{{ c.time }}</span>
          </div>
          <p class="comments-list__content">{{ c.content }}</p>
        </li>
      </ul>
      <el-empty v-else description="暂无评论" :image-size="72" />

      <div class="comments-form">
        <el-input
          v-model="draft"
          type="textarea"
          :rows="3"
          maxlength="2000"
          show-word-limit
          placeholder="写下评论…"
        />
        <el-button
          type="primary"
          class="comments-form__btn"
          :loading="submitting"
          :disabled="!draft.trim()"
          @click="submit"
        >
          发表评论
        </el-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import { ElMessage } from 'element-plus';
import * as api from '@/api/services';

const props = defineProps({
  taskId: { type: [Number, String], required: true },
});

const emit = defineEmits(['submitted']);

const loading = ref(true);
const submitting = ref(false);
const items = ref([]);
const draft = ref('');

function normalizeRow(row) {
  return {
    id: row.id,
    authorName: row.author_name || '—',
    content: row.content || '',
    time: api.formatDateTime(row.created_at),
  };
}

async function load() {
  if (props.taskId == null || props.taskId === '') {
    items.value = [];
    loading.value = false;
    return;
  }
  loading.value = true;
  try {
    const data = await api.fetchTaskComments(props.taskId);
    const rows = data.results ?? [];
    items.value = rows.map(normalizeRow);
  } catch (e) {
    items.value = [];
    ElMessage.error(e.message || '加载评论失败');
  } finally {
    loading.value = false;
  }
}

async function submit() {
  const text = draft.value.trim();
  if (!text || props.taskId == null) return;
  submitting.value = true;
  try {
    await api.createTaskComment(props.taskId, { content: text });
    draft.value = '';
    ElMessage.success('已发表');
    await load();
    emit('submitted');
  } catch (e) {
    ElMessage.error(e.message || '发表失败');
  } finally {
    submitting.value = false;
  }
}

watch(
  () => props.taskId,
  () => {
    draft.value = '';
    load();
  },
  { immediate: true },
);
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.comments-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-height: 200px;
}

.comments-list {
  list-style: none;
  margin: 0;
  padding: 0;
  max-height: min(48vh, 420px);
  overflow-y: auto;
}

.comments-list__item {
  padding: 12px 0;
  border-bottom: 1px solid rgba(30, 58, 95, 0.08);

  &:last-child {
    border-bottom: none;
  }
}

.comments-list__head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 6px;
}

.comments-list__author {
  font-size: 13px;
  font-weight: 600;
  color: $pm-text-main;
}

.comments-list__time {
  font-size: 12px;
  color: $pm-text-weak;
  flex-shrink: 0;
}

.comments-list__content {
  margin: 0;
  font-size: 14px;
  line-height: 1.55;
  color: $pm-text-sub;
  white-space: pre-wrap;
  word-break: break-word;
}

.comments-form {
  padding-top: 4px;
  border-top: 1px solid rgba(30, 58, 95, 0.1);
}

.comments-form__btn {
  margin-top: 10px;
}
</style>
