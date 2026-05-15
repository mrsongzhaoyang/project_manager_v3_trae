<template>
  <article
    :class="['task-card', `task-card--${task.status}`]"
    role="button"
    tabindex="0"
    draggable="true"
    @click="emit('edit', task)"
    @keydown.enter.prevent="emit('edit', task)"
    @dragstart="onDragStart"
  >
    <div class="task-card__accent" aria-hidden="true" />
    <div class="task-card__top">
      <div class="task-card__icon" aria-hidden="true">
        <el-icon><DocumentChecked /></el-icon>
      </div>
      <div class="task-card__head-main">
        <h3 class="task-card__title">{{ task.title }}</h3>
      </div>
    </div>
    <p class="task-card__desc">{{ task.description || '暂无描述' }}</p>
    <div class="task-card__tags">
      <el-tag size="small" effect="dark" class="task-card__tag-priority">{{ task.priority }}</el-tag>
      <el-tag size="small" effect="plain" type="info" class="task-card__tag-user">{{ task.assignee }}</el-tag>
    </div>
    <div class="task-card__meta">
      <span class="task-card__meta-item">
        <span class="task-card__meta-k">开始</span>
        {{ task.startDate }}
      </span>
      <span class="task-card__meta-item">
        <span class="task-card__meta-k">截止</span>
        {{ task.dueDate }}
      </span>
      <span class="task-card__meta-right">
        <span class="task-card__meta-item">评论 {{ task.comments }}</span>
        <span class="task-card__meta-dot" aria-hidden="true" />
        <span class="task-card__meta-item">附件 {{ task.attachments }}</span>
      </span>
    </div>
  </article>
</template>

<script setup>
import { DocumentChecked } from '@element-plus/icons-vue';

const props = defineProps({
  task: { type: Object, required: true },
});

const emit = defineEmits(['edit']);

function onDragStart(e) {
  e.dataTransfer.effectAllowed = 'move';
  e.dataTransfer.setData('text/task-id', props.task.id);
}
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.task-card {
  --tc-accent: #{$pm-primary-light};
  position: relative;
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.88) 0%, rgba(255, 255, 255, 0.5) 100%);
  border-radius: $pm-radius-lg;
  box-shadow:
    0 0 0 1px rgba(255, 255, 255, 0.95) inset,
    0 8px 28px rgba(30, 50, 90, 0.08);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 14px 14px 14px 12px;
  margin-bottom: 12px;
  cursor: pointer;
  border: 1px solid rgba(255, 255, 255, 0.85);
  transition:
    box-shadow 0.2s ease,
    transform 0.2s ease,
    border-color 0.2s ease;

  &:hover {
    box-shadow:
      0 0 0 1px rgba(59, 91, 219, 0.15) inset,
      0 14px 36px rgba(30, 50, 90, 0.12);
    transform: translateY(-2px);
    border-color: rgba(59, 91, 219, 0.22);
  }

  &:active {
    cursor: grabbing;
  }

  &:focus-visible {
    outline: 2px solid rgba(59, 91, 219, 0.45);
    outline-offset: 2px;
  }

  &--todo {
    --tc-accent: #{$pm-warning};
  }

  &--doing {
    --tc-accent: #{$pm-primary-light};
  }

  &--done {
    --tc-accent: #{$pm-success};
  }

  &--closed {
    --tc-accent: #{$pm-text-weak};
  }
}

.task-card__accent {
  position: absolute;
  left: 0;
  top: 12px;
  bottom: 12px;
  width: 4px;
  border-radius: 0 4px 4px 0;
  background: var(--tc-accent);
}

.task-card__top {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  padding-left: 6px;
}

.task-card__icon {
  flex-shrink: 0;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: linear-gradient(135deg, rgba(59, 91, 219, 0.15), rgba(30, 50, 90, 0.06));
  display: flex;
  align-items: center;
  justify-content: center;
  color: $pm-primary-dark;
}

.task-card__head-main {
  flex: 1;
  min-width: 0;
}

.task-card__title {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: $pm-text-main;
  line-height: 1.35;
  letter-spacing: 0.01em;
}

.task-card__desc {
  margin: 10px 0 0;
  padding-left: 6px;
  font-size: 13px;
  color: $pm-text-sub;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 2.6em;
}

.task-card__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 12px;
  padding-left: 6px;
}

.task-card__tag-priority {
  border: none !important;
  font-weight: 500;
}

.task-card__tag-user {
  font-weight: 500;
}

.task-card__meta {
  margin-top: 12px;
  padding: 10px 8px 0 6px;
  border-top: 1px dashed rgba(30, 50, 90, 0.12);
  font-size: 12px;
  color: $pm-text-weak;
  display: flex;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.task-card__meta-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.task-card__meta-k {
  color: $pm-text-sub;
  font-weight: 500;
}

.task-card__meta-right {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.task-card__meta-dot {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: $pm-text-weak;
  opacity: 0.7;
}
</style>
