<template>
  <el-drawer
    :model-value="modelValue"
    class="task-edit-drawer"
    direction="rtl"
    size="540px"
    destroy-on-close
    :close-on-click-modal="true"
    @update:model-value="onVisible"
  >
    <template #header>
      <div class="drawer-head">
        <h2 class="drawer-head__title">编辑任务</h2>
        <p v-if="form.title" class="drawer-head__sub">{{ form.title }}</p>
      </div>
    </template>

    <div v-if="task?.id" class="drawer-body">
      <el-skeleton v-if="initialLoading" :rows="8" animated />

      <template v-else>
        <section class="section">
          <h3 class="section__title">基本信息</h3>
          <el-form label-width="96px" class="edit-form">
            <el-form-item label="标题" required>
              <el-input v-model="form.title" maxlength="255" show-word-limit />
            </el-form-item>
            <el-form-item label="描述">
              <el-input v-model="form.description" type="textarea" :rows="3" maxlength="2000" show-word-limit />
            </el-form-item>
            <el-form-item label="状态">
              <el-select v-model="form.status" style="width: 100%">
                <el-option
                  v-for="o in TASK_STATUS_OPTIONS"
                  :key="o.value"
                  :label="o.label"
                  :value="o.value"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="优先级">
              <el-select v-model="form.priority" style="width: 100%">
                <el-option
                  v-for="o in TASK_PRIORITY_OPTIONS"
                  :key="o.value"
                  :label="o.label"
                  :value="o.value"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="负责人" required>
              <el-select
                v-model="form.assignee_id"
                placeholder="项目成员"
                filterable
                style="width: 100%"
                :loading="membersLoading"
              >
                <el-option
                  v-for="m in memberOptions"
                  :key="m.user_id"
                  :label="memberLabel(m)"
                  :value="m.user_id"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="开始日期" required>
              <el-date-picker
                v-model="form.start_date"
                type="date"
                value-format="YYYY-MM-DD"
                placeholder="选择日期"
                style="width: 100%"
                clearable
              />
            </el-form-item>
            <el-form-item label="截止日期" required>
              <el-date-picker
                v-model="form.due_date"
                type="date"
                value-format="YYYY-MM-DD"
                placeholder="选择日期"
                style="width: 100%"
                clearable
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="saving" @click="saveTask">保存修改</el-button>
              <el-button type="danger" plain :loading="deleting" @click="confirmDelete">删除任务</el-button>
            </el-form-item>
          </el-form>
        </section>

        <el-divider />

        <section class="section section--comments">
          <h3 class="section__title">评论</h3>
          <p class="section__hint">在此查看与发表本任务的评论。</p>
          <TaskCommentsPanel :task-id="task.id" @submitted="onCommentsChanged" />
        </section>
      </template>
    </div>
  </el-drawer>
</template>

<script setup>
import { reactive, ref, watch } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import * as api from '@/api/services';
import { TASK_PRIORITY_OPTIONS, TASK_STATUS_OPTIONS } from '@/utils/labels';
import TaskCommentsPanel from './TaskCommentsPanel.vue';

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  task: { type: Object, default: null },
  projectId: { type: [Number, String], default: null },
});

const emit = defineEmits(['update:modelValue', 'saved', 'deleted']);

const initialLoading = ref(false);
const membersLoading = ref(false);
const saving = ref(false);
const deleting = ref(false);
const memberOptions = ref([]);

const form = reactive({
  title: '',
  description: '',
  status: 'todo',
  priority: 'medium',
  assignee_id: null,
  start_date: '',
  due_date: '',
});

function memberLabel(m) {
  const dn = (m.display_name || '').trim();
  if (dn) return `${dn}（${m.username}）`;
  return m.username || String(m.user_id);
}

function onVisible(v) {
  emit('update:modelValue', v);
}

function applyFromDetail(raw) {
  form.title = raw.title || '';
  form.description = raw.description || '';
  form.status = raw.status || 'todo';
  form.priority = raw.priority || 'medium';
  form.assignee_id = raw.assignee_id ?? null;
  form.start_date = raw.start_date ? String(raw.start_date).slice(0, 10) : '';
  form.due_date = raw.due_date ? String(raw.due_date).slice(0, 10) : '';
}

async function loadMembers() {
  const pid = props.projectId;
  if (pid == null || pid === '') {
    memberOptions.value = [];
    return;
  }
  membersLoading.value = true;
  try {
    memberOptions.value = await api.fetchProjectMembers(pid);
  } catch {
    memberOptions.value = [];
  } finally {
    membersLoading.value = false;
  }
}

async function loadAll() {
  if (!props.task?.id) return;
  initialLoading.value = true;
  try {
    const raw = await api.fetchTaskDetail(props.task.id);
    applyFromDetail(raw);
    await loadMembers();
  } catch (e) {
    ElMessage.error(e.message || '加载任务失败');
    applyFromDetail({
      title: props.task.title,
      description: props.task.description,
      status: props.task.status,
      priority: props.task.priorityValue || 'medium',
      assignee_id: props.task.assigneeId,
      start_date: props.task.startRaw || '',
      due_date: props.task.dueRaw || '',
    });
    await loadMembers();
  } finally {
    initialLoading.value = false;
  }
}

watch(
  () => [props.modelValue, props.task?.id],
  ([open]) => {
    if (open && props.task?.id) {
      loadAll();
    }
  },
);

async function saveTask() {
  if (!props.task?.id) return;
  if (!form.title.trim()) {
    ElMessage.warning('请填写标题');
    return;
  }
  if (form.assignee_id == null) {
    ElMessage.warning('请选择负责人');
    return;
  }
  if (!form.start_date) {
    ElMessage.warning('请选择开始日期');
    return;
  }
  if (!form.due_date) {
    ElMessage.warning('请选择截止日期');
    return;
  }
  saving.value = true;
  try {
    await api.patchTaskApi(props.task.id, {
      title: form.title.trim(),
      description: form.description || '',
      status: form.status,
      priority: form.priority,
      assignee_id: form.assignee_id,
      start_date: form.start_date || null,
      due_date: form.due_date,
    });
    ElMessage.success('已保存');
    emit('saved');
  } catch (e) {
    ElMessage.error(e.message || '保存失败');
  } finally {
    saving.value = false;
  }
}

function onCommentsChanged() {
  emit('saved');
}

async function confirmDelete() {
  if (!props.task?.id) return;
  try {
    await ElMessageBox.confirm(`确定删除任务「${form.title || props.task.title}」？此操作不可恢复。`, '删除任务', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消',
    });
  } catch {
    return;
  }
  deleting.value = true;
  try {
    await api.deleteTaskApi(props.task.id);
    ElMessage.success('已删除');
    emit('update:modelValue', false);
    emit('deleted');
  } catch (e) {
    ElMessage.error(e.message || '删除失败');
  } finally {
    deleting.value = false;
  }
}
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;

.drawer-head {
  padding-right: 32px;
}

.drawer-head__title {
  margin: 0;
  font-size: 17px;
  font-weight: 600;
  color: $pm-text-main;
}

.drawer-head__sub {
  margin: 6px 0 0;
  font-size: 13px;
  color: $pm-text-sub;
  line-height: 1.4;
}

.drawer-body {
  padding-bottom: 24px;
}

.section__title {
  margin: 0 0 12px;
  font-size: 15px;
  font-weight: 600;
  color: $pm-text-main;
}

.section__hint {
  margin: 0 0 16px;
  font-size: 13px;
  color: $pm-text-sub;
  line-height: 1.45;
}

.section--comments :deep(.comments-panel) {
  padding-top: 0;
}

.section--comments :deep(.comments-list) {
  max-height: min(36vh, 320px);
}

.edit-form {
  max-width: 100%;
}
</style>

<style lang="scss">
.task-edit-drawer.el-drawer .el-drawer__header {
  margin-bottom: 12px;
}
</style>
