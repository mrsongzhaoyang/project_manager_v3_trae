/** 与 database-design.md / 后端枚举一致 */

export const PROJECT_STATUS_OPTIONS = [
  { value: 'planning', label: '规划中' },
  { value: 'active', label: '进行中' },
  { value: 'archived', label: '已归档' },
];

export const PROJECT_STATUS_LABEL = {
  planning: '规划中',
  active: '进行中',
  archived: '已归档',
};

export const TASK_PRIORITY_LABEL = {
  high: '高',
  medium: '中',
  low: '低',
};

/** 任务看板 / 编辑表单 */
export const TASK_STATUS_OPTIONS = [
  { value: 'todo', label: '待处理' },
  { value: 'doing', label: '进行中' },
  { value: 'done', label: '已完成' },
  { value: 'closed', label: '已关闭' },
];

export const TASK_PRIORITY_OPTIONS = [
  { value: 'high', label: '高' },
  { value: 'medium', label: '中' },
  { value: 'low', label: '低' },
];

export const LOG_TYPE_LABEL = {
  task: '任务',
  file: '文件',
  project: '项目',
  other: '其他',
};
