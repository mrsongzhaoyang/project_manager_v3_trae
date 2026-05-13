INSERT IGNORE INTO auth_user (username, password, email, first_name, last_name, is_superuser, is_staff, is_active, date_joined) VALUES
('demo', 'pbkdf2_sha256$320000$uB7fNtJZ8K9d2R5m6B1v0C4e7Q3w8X6c9Z2p1O5l8K7j4H2g1F0', 'demo@example.com', 'Demo', 'User', 0, 0, 1, '2026-05-02 00:00:00'),
('zhangsan', 'pbkdf2_sha256$320000$uB7fNtJZ8K9d2R5m6B1v0C4e7Q3w8X6c9Z2p1O5l8K7j4H2g1F0', 'zs@example.com', '张', '三', 0, 0, 1, '2026-05-03 00:00:00'),
('lisi', 'pbkdf2_sha256$320000$uB7fNtJZ8K9d2R5m6B1v0C4e7Q3w8X6c9Z2p1O5l8K7j4H2g1F0', 'ls@example.com', '李', '四', 0, 0, 1, '2026-05-04 00:00:00'),
('wangwu', 'pbkdf2_sha256$320000$uB7fNtJZ8K9d2R5m6B1v0C4e7Q3w8X6c9Z2p1O5l8K7j4H2g1F0', 'ww@example.com', '王', '五', 0, 0, 1, '2026-05-05 00:00:00'),
('zhaoliu', 'pbkdf2_sha256$320000$uB7fNtJZ8K9d2R5m6B1v0C4e7Q3w8X6c9Z2p1O5l8K7j4H2g1F0', 'zl@example.com', '赵', '六', 0, 0, 1, '2026-05-06 00:00:00'),
('qianqi', 'pbkdf2_sha256$320000$uB7fNtJZ8K9d2R5m6B1v0C4e7Q3w8X6c9Z2p1O5l8K7j4H2g1F0', 'qq@example.com', '钱', '七', 0, 0, 1, '2026-05-07 00:00:00');

INSERT INTO projects_project (name, description, status, member_count, created_at, updated_at, owner_id) VALUES
('星云协作平台', '企业内部项目协作与文档沉淀', 'active', 5, NOW(), NOW(), (SELECT id FROM auth_user WHERE username='zhangsan')),
('移动端改版', '优化导航结构与任务流转体验', 'planning', 1, NOW(), NOW(), (SELECT id FROM auth_user WHERE username='zhaoliu')),
('数据看板 2.0', '指标口径统一与图表组件抽象', 'active', 1, NOW(), NOW(), (SELECT id FROM auth_user WHERE username='lisi')),
('客户门户', '外部客户查看进度与交付物', 'archived', 1, NOW(), NOW(), (SELECT id FROM auth_user WHERE username='qianqi'));