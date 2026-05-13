<template>
  <div class="page-wrap">
    <h1 class="page-title">仪表盘</h1>
    <p class="page-sub">
      支持<strong>全部项目</strong>汇总与<strong>按单个项目</strong>查看指标；数据来自
      <code>GET /api/v1/dashboard/summary/</code>（可选参数 <code>project_id</code>）。
    </p>

    <div class="scope-bar">
      <el-radio-group v-model="viewMode" size="default" @change="onViewModeChange">
        <el-radio-button value="all">全部项目</el-radio-button>
        <el-radio-button value="project" :disabled="!projectStore.list.length">
          按项目
        </el-radio-button>
      </el-radio-group>
      <el-select
        v-if="viewMode === 'project'"
        v-model="scopedProjectId"
        placeholder="选择项目"
        filterable
        class="scope-bar__select"
        @change="load"
      >
        <el-option
          v-for="p in projectStore.list"
          :key="p.id"
          :label="p.name"
          :value="p.id"
        />
      </el-select>
      <span v-if="viewMode === 'project' && scopeHint" class="scope-bar__hint">{{ scopeHint }}</span>
    </div>

    <el-skeleton v-if="loading" :rows="6" animated />
    <template v-else>
      <el-row :gutter="16" class="stats-row">
        <el-col :xs="24" :sm="8">
          <AppCard>
            <div class="stat">
              <span class="stat__label">{{ projectCountLabel }}</span>
              <span class="stat__value">{{ dash.stats.projectCount }}</span>
            </div>
          </AppCard>
        </el-col>
        <el-col :xs="24" :sm="8">
          <AppCard>
            <div class="stat">
              <span class="stat__label">任务数（当前范围）</span>
              <span class="stat__value">{{ dash.stats.taskCount }}</span>
            </div>
          </AppCard>
        </el-col>
        <el-col :xs="24" :sm="8">
          <AppCard>
            <div class="stat">
              <span class="stat__label">完成率（当前范围）</span>
              <span class="stat__value">{{ dash.stats.completionRate }}%</span>
            </div>
          </AppCard>
        </el-col>
      </el-row>

      <el-row :gutter="16" class="block-row">
        <el-col :xs="24" :lg="12">
          <AppCard title="任务状态分布（当前范围）">
            <div ref="chartRef" class="chart" />
          </AppCard>
        </el-col>
        <el-col :xs="24" :lg="12">
          <AppCard title="成员负载（当前范围）">
            <div v-for="m in dash.memberLoad" :key="m.user_id || m.name" class="load-row">
              <span class="load-row__name">{{ m.name }}</span>
              <el-progress :percentage="m.percent" :stroke-width="10" />
            </div>
            <el-empty v-if="!dash.memberLoad.length" description="暂无数据" />
          </AppCard>
        </el-col>
      </el-row>

      <AppCard title="近期任务（当前范围）" class="recent-card">
        <el-table :data="dash.recentTasks" size="small" stripe style="width: 100%">
          <el-table-column prop="title" label="任务" min-width="160" />
          <el-table-column prop="status" label="状态" width="100" />
          <el-table-column prop="project" label="所属项目" min-width="140" />
        </el-table>
      </AppCard>
    </template>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, shallowRef, watch, nextTick } from 'vue';
import * as echarts from 'echarts';
import { ElMessage } from 'element-plus';
import AppCard from '@/components/Common/AppCard.vue';
import * as api from '@/api/services';
import { useProjectStore } from '@/stores/project';

const projectStore = useProjectStore();

const loading = ref(true);
const viewMode = ref('all');
const scopedProjectId = ref(null);

const dash = ref({
  scope: { mode: 'all', project: null },
  stats: { projectCount: 0, taskCount: 0, completionRate: 0 },
  memberLoad: [],
  recentTasks: [],
  taskStatusPie: [],
});

const projectCountLabel = computed(() =>
  dash.value.scope?.mode === 'project' ? '当前项目' : '项目数（可访问范围）',
);

const scopeHint = computed(() => {
  const p = dash.value.scope?.project;
  if (p?.name) return `当前：${p.name}`;
  return '';
});

const chartRef = ref(null);
const chart = shallowRef(null);

function mapSummary(raw) {
  return {
    scope: raw.scope || { mode: 'all', project: null },
    stats: {
      projectCount: raw.stats?.project_count ?? 0,
      taskCount: raw.stats?.task_count ?? 0,
      completionRate: raw.stats?.completion_rate ?? 0,
    },
    memberLoad: raw.member_load || [],
    taskStatusPie: raw.task_status_pie || [],
    recentTasks: (raw.recent_tasks || []).map((t) => ({
      title: t.title,
      status: t.status_label || t.status,
      project: t.project_name,
    })),
  };
}

function renderChart() {
  if (!chartRef.value) return;
  if (!chart.value) {
    chart.value = echarts.init(chartRef.value);
  }
  const pie = dash.value.taskStatusPie || [];
  chart.value.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item' },
    legend: {
      bottom: 0,
      textStyle: { color: '#5E6470', fontSize: 12 },
    },
    series: [
      {
        name: '任务状态',
        type: 'pie',
        radius: ['40%', '68%'],
        avoidLabelOverlap: true,
        itemStyle: { borderRadius: 6, borderColor: 'rgba(255,255,255,0.9)', borderWidth: 2 },
        label: { formatter: '{b}\n{d}%', color: '#5E6470' },
        data: pie.map((x) => ({ name: x.label || x.name, value: x.value })),
        color: ['#f59e0b', '#3b5bdb', '#10b981', '#94a3b8'],
      },
    ],
  });
}

function onViewModeChange() {
  if (viewMode.value === 'project' && !projectStore.list.length) {
    viewMode.value = 'all';
    ElMessage.warning('暂无已加入的项目，无法按项目查看');
    return;
  }
  if (viewMode.value === 'project' && scopedProjectId.value == null && projectStore.list.length) {
    scopedProjectId.value = projectStore.list[0].id;
  }
  load();
}

async function load() {
  loading.value = true;
  try {
    const params = {};
    if (viewMode.value === 'project' && scopedProjectId.value != null) {
      params.project_id = scopedProjectId.value;
    }
    const raw = await api.fetchDashboardSummary(params);
    dash.value = mapSummary(raw);
  } catch (e) {
    ElMessage.error(e.message || '加载仪表盘失败');
  } finally {
    loading.value = false;
    await nextTick();
    renderChart();
  }
}

onMounted(async () => {
  await projectStore.fetchProjects();
  if (viewMode.value === 'project' && scopedProjectId.value == null && projectStore.list.length) {
    scopedProjectId.value = projectStore.list[0].id;
  }
  await load();
  window.addEventListener('resize', resize);
});

watch(
  () => dash.value.taskStatusPie,
  () => {
    nextTick(() => renderChart());
  },
  { deep: true },
);

onBeforeUnmount(() => {
  window.removeEventListener('resize', resize);
  chart.value?.dispose();
});

function resize() {
  chart.value?.resize();
}
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.page-title {
  font-size: 28px;
  font-weight: 600;
  margin: 0 0 8px;
  color: $pm-text-main;
}

.page-sub {
  margin: 0 0 16px;
  font-size: 14px;
  color: $pm-text-sub;
  line-height: 1.5;
}

.scope-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.scope-bar__select {
  width: 260px;
}

.scope-bar__hint {
  font-size: 13px;
  color: $pm-text-sub;
}

.stats-row {
  margin-bottom: 16px;
}

.block-row {
  margin-bottom: 16px;
}

.stat__label {
  display: block;
  font-size: 13px;
  color: $pm-text-sub;
  margin-bottom: 8px;
}

.stat__value {
  font-size: 26px;
  font-weight: 600;
  color: $pm-primary-dark;
}

.chart {
  height: 300px;
  width: 100%;
}

.load-row {
  margin-bottom: 14px;

  &:last-child {
    margin-bottom: 0;
  }
}

.load-row__name {
  display: inline-block;
  min-width: 48px;
  font-size: 13px;
  color: $pm-text-sub;
  margin-bottom: 6px;
}

.recent-card {
  margin-top: 4px;
}
</style>
