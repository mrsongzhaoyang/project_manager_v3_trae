/**
 * 与后端 `projects` 接口返回的 `my_project_role` 对齐：
 * `super_admin` | `project_admin` | `member`
 */

/** 超级管理员或项目管理员：创建项目、编辑项目元数据、邀请成员 */
export function canManageProject(project, user) {
  if (!user) return false;
  if (user.isSuperAdmin) return true;
  return project?.myProjectRole === 'project_admin';
}

/** 可在项目内协作（看板、建任务等）：超管 + 该项目成员（含项目管理员与普通成员） */
export function canWorkOnProject(project, user) {
  if (!user) return false;
  if (user.isSuperAdmin) return true;
  const r = project?.myProjectRole;
  return r === 'project_admin' || r === 'member';
}
