"""导入演示数据（对齐 frontend mock 结构）。"""
from datetime import date
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import UserProfile
from auditlog.models import ActivityLog
from core.access import PROJECT_ADMIN, PROJECT_MEMBER
from notifications.models import Notification
from pm_files.models import FileCategory, ProjectFile
from projects.models import Project, ProjectMember
from tasks.models import Task


class Command(BaseCommand):
    help = '创建演示用户、项目、任务等（可重复执行将跳过已存在用户名）'

    def handle(self, *args, **options):
        users_spec = [
            ('demo', 'demo@example.com', '演示用户', '项目经理'),
            ('zhangsan', 'zs@example.com', '张三', '开发'),
            ('lisi', 'ls@example.com', '李四', '开发'),
            ('wangwu', 'ww@example.com', '王五', '设计'),
            ('zhaoliu', 'zl@example.com', '赵六', '产品'),
            ('qianqi', 'qq@example.com', '钱七', '测试'),
        ]
        users = {}
        for username, email, dn, role in users_spec:
            u, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email},
            )
            # 每次执行都把演示账号密码重置为 demo123（否则「用户已存在」时从未 set_password，会无法登录）
            u.set_password('demo123')
            if not u.email:
                u.email = email
            u.save()
            prof = u.profile
            prof.display_name = dn
            prof.role = role
            prof.platform_role = (
                UserProfile.PLATFORM_SUPER_ADMIN
                if username == 'demo'
                else UserProfile.PLATFORM_MEMBER
            )
            prof.save()
            users[username] = u
            self.stdout.write(self.style.SUCCESS(f'用户 {username}'))

        cats = [
            ('需求文档', 'req'),
            ('设计稿', 'design'),
            ('计划', 'plan'),
            ('技术资料', 'tech'),
        ]
        cat_objs = {}
        for i, (name, slug) in enumerate(cats):
            c, _ = FileCategory.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'sort_order': i},
            )
            cat_objs[name] = c

        proj_specs = [
            ('星云协作平台', '企业内部项目协作与文档沉淀（演示文案）', Project.STATUS_ACTIVE),
            ('移动端改版', '优化导航结构与任务流转体验（演示文案）', Project.STATUS_PLANNING),
            ('数据看板 2.0', '指标口径统一与图表组件抽象（演示文案）', Project.STATUS_ACTIVE),
            ('客户门户', '外部客户查看进度与交付物（演示文案）', Project.STATUS_ARCHIVED),
        ]
        project_admins = {
            '星云协作平台': 'zhangsan',
            '移动端改版': 'zhaoliu',
            '数据看板 2.0': 'lisi',
            '客户门户': 'qianqi',
        }
        projects = []
        for name, desc, st in proj_specs:
            admin_u = users[project_admins[name]]
            p = Project.objects.filter(name=name).first()
            if not p:
                p = Project.objects.create(
                    name=name,
                    description=desc,
                    status=st,
                    owner=admin_u,
                )
                self.stdout.write(self.style.SUCCESS(f'项目 {name}'))
            else:
                p.owner = admin_u
                p.save(update_fields=['owner'])
            projects.append(p)

        p_main = projects[0]
        ProjectMember.objects.filter(project=p_main, user=users['demo']).delete()
        for ukey in ('zhangsan', 'lisi', 'wangwu', 'zhaoliu', 'qianqi'):
            u = users[ukey]
            pr_role = PROJECT_ADMIN if ukey == 'zhangsan' else PROJECT_MEMBER
            pm, _ = ProjectMember.objects.get_or_create(project=p_main, user=u)
            pm.project_role = pr_role
            pm.save()

        p1, p2, p3 = projects[1], projects[2], projects[3]
        for proj, admin_key in ((p1, 'zhaoliu'), (p2, 'lisi'), (p3, 'qianqi')):
            pm, _ = ProjectMember.objects.get_or_create(project=proj, user=users[admin_key])
            pm.project_role = PROJECT_ADMIN
            pm.save()

        task_rows = [
            (p_main, '梳理权限矩阵草稿', Task.ST_TODO, Task.PR_HIGH, 'zhangsan', date(2026, 5, 12)),
            (p_main, '看板列配置评审', Task.ST_DOING, Task.PR_MEDIUM, 'lisi', date(2026, 5, 10)),
            (p_main, '仪表盘图表配色走查', Task.ST_DOING, Task.PR_LOW, 'wangwu', date(2026, 5, 15)),
            (projects[1], '原型低保真迭代', Task.ST_TODO, Task.PR_MEDIUM, 'zhaoliu', date(2026, 5, 20)),
            (p_main, '发布说明模板整理', Task.ST_DONE, Task.PR_LOW, 'qianqi', date(2026, 5, 3)),
            (projects[2], '口径文档 v0.3', Task.ST_DONE, Task.PR_HIGH, 'lisi', date(2026, 4, 28)),
            (p_main, '历史迭代归档', Task.ST_CLOSED, Task.PR_LOW, 'zhangsan', date(2026, 3, 30)),
        ]
        for proj, title, st, pr, assignee_un, due in task_rows:
            assignee = users.get(assignee_un)
            if not Task.objects.filter(project=proj, title=title).exists():
                Task.objects.create(
                    project=proj,
                    title=title,
                    description='演示任务说明',
                    status=st,
                    priority=pr,
                    assignee=assignee,
                    due_date=due,
                    created_by=users['demo'],
                )

        # 同步评论数
        for t in Task.objects.all():
            t.comments_count = t.comments.count()
            t.attachments_count = t.attachments.count()
            t.save(update_fields=['comments_count', 'attachments_count'])

        rel = Path('uploads') / 'placeholder' / 'readme.txt'
        full = Path(settings.MEDIA_ROOT) / rel
        full.parent.mkdir(parents=True, exist_ok=True)
        if not full.exists():
            full.write_text('演示占位文件\n', encoding='utf-8')

        if not ProjectFile.objects.filter(original_name__contains='演示版').exists():
            ProjectFile.objects.create(
                project=p_main,
                category=cat_objs['需求文档'],
                original_name='需求说明_演示版.docx',
                storage_path=str(rel).replace('\\', '/'),
                size_bytes=1200000,
                mime_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                uploaded_by=users['zhangsan'],
            )

        logs = [
            (p_main, users['zhangsan'], '张三', ActivityLog.LT_TASK, '创建了任务「梳理权限矩阵草稿」'),
            (p_main, users['lisi'], '李四', ActivityLog.LT_TASK, '将任务「看板列配置评审」移至进行中'),
            (p_main, users['wangwu'], '王五', ActivityLog.LT_FILE, '上传了文件「交互稿_v2.fig」'),
            (projects[1], users['zhaoliu'], '赵六', ActivityLog.LT_PROJECT, '新建项目「移动端改版」（演示）'),
            (projects[2], users['qianqi'], '钱七', ActivityLog.LT_OTHER, '导出活动日志（演示操作）'),
        ]
        if ActivityLog.objects.count() < 3:
            for proj, actor, snap, lt, action in logs:
                ActivityLog.objects.get_or_create(
                    project=proj,
                    action=action,
                    defaults={
                        'actor': actor,
                        'actor_name_snapshot': snap,
                        'log_type': lt,
                        'occurred_at': timezone.now(),
                    },
                )

        demo_u = users['demo']
        if Notification.objects.filter(user=demo_u).count() < 2:
            Notification.objects.create(
                user=demo_u,
                text='您有 3 条任务即将到期（演示）',
                is_read=False,
            )
            Notification.objects.create(
                user=demo_u,
                text='李四 在「星云协作平台」中 @ 您',
                is_read=False,
            )

        self.stdout.write(self.style.SUCCESS('seed_demo 完成。默认密码均为 demo123'))
