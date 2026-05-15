SET FOREIGN_KEY_CHECKS = 0;

DELETE FROM notifications_notification;
DELETE FROM audit_activity_log;
DELETE FROM tasks_task_comment;
DELETE FROM tasks_task;
DELETE FROM projects_project_member;
DELETE FROM projects_project;
DELETE FROM accounts_user_profile WHERE user_id NOT IN (SELECT id FROM auth_user WHERE username = 'admin');
DELETE FROM auth_user WHERE username != 'admin';

SET FOREIGN_KEY_CHECKS = 1;

ALTER TABLE tasks_task AUTO_INCREMENT = 1;
ALTER TABLE projects_project AUTO_INCREMENT = 1;
ALTER TABLE auth_user AUTO_INCREMENT = 2;

SELECT '数据清理完成，仅保留 admin 用户' AS result;