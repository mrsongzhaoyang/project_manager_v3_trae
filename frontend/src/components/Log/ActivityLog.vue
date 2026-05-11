<template>
  <div class="activity-log">
    <div
      v-for="(item, idx) in items"
      :key="item.id"
      class="activity-log__item"
    >
      <div class="activity-log__line" aria-hidden="true">
        <span class="activity-log__dot" />
        <span
          v-if="idx < items.length - 1"
          class="activity-log__stem"
        />
      </div>
      <div class="activity-log__card">
        <div class="activity-log__actor">{{ item.actor }}</div>
        <div class="activity-log__action">{{ item.action }}</div>
        <div class="activity-log__meta">
          <el-tag size="small" effect="plain">{{ item.type }}</el-tag>
          <span>{{ item.time }}</span>
        </div>
      </div>
    </div>
    <el-empty v-if="!items.length" description="暂无日志（演示）" />
  </div>
</template>

<script setup>
defineProps({
  items: { type: Array, default: () => [] },
});
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.activity-log {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.activity-log__item {
  display: flex;
  gap: 16px;
}

.activity-log__line {
  width: 24px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.activity-log__dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: $pm-primary-light;
  border: 2px solid rgba(59, 130, 246, 0.35);
  margin-top: 6px;
}

.activity-log__stem {
  flex: 1;
  width: 2px;
  background: $pm-border;
  margin: 4px 0 0;
  min-height: 24px;
}

.activity-log__card {
  flex: 1;
  background: #fff;
  border-radius: $pm-radius;
  box-shadow: $pm-shadow-sm;
  border: 1px solid $pm-border;
  padding: 14px 16px;
  margin-bottom: 16px;
}

.activity-log__actor {
  font-weight: 600;
  color: $pm-text-main;
  font-size: 14px;
}

.activity-log__action {
  margin-top: 6px;
  color: $pm-text-main;
  font-size: 14px;
  line-height: 1.5;
}

.activity-log__meta {
  margin-top: 10px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 12px;
  color: $pm-text-weak;
}
</style>
