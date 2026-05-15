<template>
  <div class="gantt">
    <p v-if="!tasks.length" class="gantt__empty">当前筛选下暂无任务</p>
    <div v-else class="gantt__scroll">
      <div class="gantt__inner" :style="{ minWidth: `${labelW + dayList.length * cellW}px` }">
        <div class="gantt__header">
          <div class="gantt__corner" :style="{ width: `${labelW}px` }">任务</div>
          <div class="gantt__days">
            <div
              v-for="d in dayList"
              :key="d.key"
              class="gantt__day"
              :class="{ 'gantt__day--weekend': d.isWeekend }"
            >
              <span class="gantt__day-m">{{ d.monthDay }}</span>
              <span class="gantt__day-w">{{ d.weekLabel }}</span>
            </div>
          </div>
        </div>
        <div
          v-for="row in chartRows"
          :key="row.id"
          class="gantt__row"
          role="button"
          tabindex="0"
          @click="emit('edit', row.task)"
          @keydown.enter.prevent="emit('edit', row.task)"
        >
          <div class="gantt__label" :style="{ width: `${labelW}px` }">
            <span class="gantt__label-title">{{ row.title }}</span>
            <span class="gantt__label-meta">{{ row.assignee }}</span>
          </div>
          <div class="gantt__track" :style="{ width: `${dayList.length * cellW}px` }">
            <div class="gantt__track-bg">
              <span v-for="d in dayList" :key="`g-${row.id}-${d.key}`" class="gantt__cell" />
            </div>
            <div
              v-if="row.bar"
              class="gantt__bar"
              :class="`gantt__bar--${row.status}`"
              :title="row.barTitle"
              :style="row.barStyle"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  tasks: { type: Array, default: () => [] },
});

const emit = defineEmits(['edit']);

const cellW = 28;
const labelW = 220;

const WEEK = ['日', '一', '二', '三', '四', '五', '六'];

function atMidnight(s) {
  if (!s) return null;
  const p = String(s).slice(0, 10);
  const parts = p.split('-').map((x) => parseInt(x, 10));
  if (parts.length !== 3 || parts.some((n) => !Number.isFinite(n))) return null;
  const [y, m, d] = parts;
  return new Date(y, m - 1, d);
}

function dateKey(dt) {
  const y = dt.getFullYear();
  const mo = String(dt.getMonth() + 1).padStart(2, '0');
  const da = String(dt.getDate()).padStart(2, '0');
  return `${y}-${mo}-${da}`;
}

const dayList = computed(() => {
  let min = null;
  let max = null;
  for (const t of props.tasks) {
    const st = atMidnight(t.startRaw);
    const du = atMidnight(t.dueRaw);
    for (const dt of [st, du]) {
      if (!dt) continue;
      if (!min || dt < min) min = dt;
      if (!max || dt > max) max = dt;
    }
  }
  const dayMs = 86400000;
  if (!min || !max) {
    const t0 = new Date();
    t0.setHours(0, 0, 0, 0);
    min = t0;
    max = new Date(t0.getTime() + 13 * dayMs);
  } else {
    min = new Date(min.getTime() - dayMs);
    max = new Date(max.getTime() + dayMs);
  }
  const list = [];
  for (let x = min.getTime(); x <= max.getTime(); x += dayMs) {
    const d = new Date(x);
    const wd = d.getDay();
    list.push({
      key: dateKey(d),
      monthDay: `${d.getMonth() + 1}/${d.getDate()}`,
      weekLabel: WEEK[wd],
      isWeekend: wd === 0 || wd === 6,
    });
  }
  return list;
});

const chartRows = computed(() => {
  const days = dayList.value;
  const n = days.length;
  if (!n) return [];
  const minD = atMidnight(days[0].key);
  const dayMs = 86400000;
  const totalDays = n;

  return props.tasks.map((t) => {
    const st = atMidnight(t.startRaw);
    const du = atMidnight(t.dueRaw);
    let barStart = st || du;
    let barEnd = du || st;
    if (!barStart || !barEnd) {
      return {
        id: t.id,
        task: t,
        title: t.title,
        assignee: t.assignee,
        status: t.status,
        bar: false,
      };
    }
    if (barEnd < barStart) barEnd = barStart;
    const clipStart = barStart < minD ? minD : barStart;
    const maxD = new Date(minD.getTime() + (n - 1) * dayMs);
    const clipEnd = barEnd > maxD ? maxD : barEnd;
    const i0 = Math.round((clipStart - minD) / dayMs);
    const i1 = Math.round((clipEnd - minD) / dayMs);
    const leftPct = (i0 / totalDays) * 100;
    const seg = Math.max(1, i1 - i0 + 1);
    const widthPct = (seg / totalDays) * 100;
    const barTitle = `${t.startRaw || '—'} → ${t.dueRaw || '—'} · ${t.assignee}`;
    return {
      id: t.id,
      task: t,
      title: t.title,
      assignee: t.assignee,
      status: t.status,
      bar: true,
      barTitle,
      barStyle: {
        left: `${leftPct}%`,
        width: `${widthPct}%`,
      },
    };
  });
});
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.gantt {
  min-height: 320px;
  border-radius: $pm-radius-lg;
  border: 1px solid rgba(30, 50, 90, 0.1);
  background: rgba(255, 255, 255, 0.55);
  backdrop-filter: blur(10px);
}

.gantt__empty {
  margin: 0;
  padding: 48px 16px;
  text-align: center;
  font-size: 14px;
  color: $pm-text-weak;
}

.gantt__scroll {
  overflow-x: auto;
  padding: 12px 8px 16px;
}

.gantt__inner {
  min-width: min(100%, 640px);
}

.gantt__header {
  display: flex;
  align-items: stretch;
  border-bottom: 1px solid rgba(30, 50, 90, 0.12);
  margin-bottom: 4px;
}

.gantt__corner {
  flex-shrink: 0;
  padding: 8px 10px;
  font-size: 12px;
  font-weight: 600;
  color: $pm-text-sub;
  display: flex;
  align-items: flex-end;
}

.gantt__days {
  display: flex;
  flex: 1;
}

.gantt__day {
  flex: 0 0 28px;
  width: 28px;
  text-align: center;
  padding: 6px 0 8px;
  font-size: 10px;
  color: $pm-text-weak;
  border-left: 1px solid rgba(30, 50, 90, 0.06);
  display: flex;
  flex-direction: column;
  gap: 2px;

  &--weekend {
    background: rgba(59, 91, 219, 0.04);
  }
}

.gantt__day-m {
  font-weight: 600;
  color: $pm-text-sub;
  font-size: 11px;
}

.gantt__row {
  display: flex;
  align-items: stretch;
  min-height: 52px;
  border-bottom: 1px solid rgba(30, 50, 90, 0.06);
  cursor: pointer;
  transition: background 0.15s ease;

  &:hover {
    background: rgba(59, 91, 219, 0.05);
  }

  &:focus-visible {
    outline: 2px solid rgba(59, 91, 219, 0.35);
    outline-offset: -2px;
  }
}

.gantt__label {
  flex-shrink: 0;
  padding: 8px 10px 8px 4px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 4px;
  border-right: 1px solid rgba(30, 50, 90, 0.08);
}

.gantt__label-title {
  font-size: 13px;
  font-weight: 600;
  color: $pm-text-main;
  line-height: 1.3;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.gantt__label-meta {
  font-size: 11px;
  color: $pm-text-weak;
}

.gantt__track {
  position: relative;
  flex-shrink: 0;
}

.gantt__track-bg {
  display: flex;
  height: 100%;
  min-height: 52px;
}

.gantt__cell {
  flex: 0 0 28px;
  width: 28px;
  border-left: 1px solid rgba(30, 50, 90, 0.05);
  box-sizing: border-box;
}

.gantt__bar {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  height: 18px;
  border-radius: 6px;
  min-width: 6px;
  box-shadow: 0 1px 3px rgba(30, 50, 90, 0.12);

  &--todo {
    background: linear-gradient(90deg, #f0a020, #f7c56a);
  }

  &--doing {
    background: linear-gradient(90deg, #5b6fd8, #8fa0f0);
  }

  &--done {
    background: linear-gradient(90deg, #3aa67a, #6bcd9a);
  }

  &--closed {
    background: linear-gradient(90deg, #9aa3b5, #c5cad6);
  }
}
</style>
