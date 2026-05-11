"""
覆盖 api/v1 下全部路由的集成测试（JWT + 信封响应）。
"""
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import UserProfile
from auditlog.models import ActivityLog
from core.access import PROJECT_ADMIN, PROJECT_MEMBER
from notifications.models import Notification
from pm_files.models import FileCategory, ProjectFile
from projects.models import Project, ProjectMember
from tasks.models import Task, TaskComment

API = '/api/v1'


def envelope_data(response):
    assert response.get('Content-Type', '').startswith(
        'application/json',
    ), f'expected JSON, got {response.get("Content-Type")}'
    body = response.json()
    assert body.get('code') == 0, body
    return body.get('data')


class ApiIntegrationFixturesMixin:
    """构造超级管理员、项目管理员、普通成员及示例项目/任务/通知。"""

    @classmethod
    def setUpTestData(cls):
        cls.password = 'test-pass-123'

        cls.super_u = User.objects.create_user(username='api_super', password=cls.password)
        cls.super_u.profile.platform_role = UserProfile.PLATFORM_SUPER_ADMIN
        cls.super_u.profile.display_name = '超级管理员'
        cls.super_u.profile.save()

        cls.pm_u = User.objects.create_user(username='api_pm', password=cls.password)
        cls.pm_u.profile.display_name = '项目管理员'
        cls.pm_u.profile.save()

        cls.mem_u = User.objects.create_user(username='api_member', password=cls.password)
        cls.mem_u.profile.display_name = '普通成员'
        cls.mem_u.profile.save()

        cls.out_u = User.objects.create_user(username='api_outsider', password=cls.password)
        cls.out_u.profile.save()

        cls.project = Project.objects.create(
            name='API 测试项目',
            description='desc',
            status=Project.STATUS_ACTIVE,
            owner=cls.pm_u,
        )
        ProjectMember.objects.create(
            project=cls.project,
            user=cls.pm_u,
            project_role=PROJECT_ADMIN,
        )
        ProjectMember.objects.create(
            project=cls.project,
            user=cls.mem_u,
            project_role=PROJECT_MEMBER,
        )

        cls.other_project = Project.objects.create(
            name='隔离项目',
            description='',
            status=Project.STATUS_PLANNING,
            owner=cls.out_u,
        )
        ProjectMember.objects.create(
            project=cls.other_project,
            user=cls.out_u,
            project_role=PROJECT_ADMIN,
        )

        cls.task = Task.objects.create(
            project=cls.project,
            title='接口测试任务',
            description='',
            status=Task.ST_TODO,
            priority=Task.PR_MEDIUM,
            assignee=cls.mem_u,
            created_by=cls.pm_u,
        )
        cls.comment = TaskComment.objects.create(
            task=cls.task,
            author=cls.pm_u,
            content='一条评论',
        )

        cls.cat = FileCategory.objects.create(name='接口分类', slug='api_cat', sort_order=0)
        cls.pfile = ProjectFile.objects.create(
            project=cls.project,
            category=cls.cat,
            original_name='a.txt',
            storage_path='uploads/api/a.txt',
            size_bytes=4,
            mime_type='text/plain',
            uploaded_by=cls.pm_u,
        )
        media_path = Path(settings.MEDIA_ROOT) / cls.pfile.storage_path
        media_path.parent.mkdir(parents=True, exist_ok=True)
        media_path.write_text('test', encoding='utf-8')

        cls.log = ActivityLog.objects.create(
            project=cls.project,
            actor=cls.pm_u,
            actor_name_snapshot='PM',
            action='演示日志',
            log_type=ActivityLog.LT_TASK,
            occurred_at=timezone.now(),
        )

        cls.note = Notification.objects.create(
            user=cls.mem_u,
            text='未读通知',
            is_read=False,
        )


class TestAuthAndUser(ApiIntegrationFixturesMixin, TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_login_refresh_me_logout(self):
        # register
        r = self.client.post(
            f'{API}/auth/register/',
            {
                'username': 'new_api_user',
                'password': 'reg-pass-99',
                'email': 'n@example.com',
                'display_name': '新用户',
            },
            format='json',
        )
        self.assertEqual(r.status_code, 201)
        reg = r.json()
        self.assertEqual(reg.get('code'), 0)
        self.assertEqual(reg['data']['user']['username'], 'new_api_user')
        self.assertEqual(reg['data']['user']['platform_role'], UserProfile.PLATFORM_MEMBER)

        # login
        r = self.client.post(
            f'{API}/auth/login/',
            {'username': 'api_super', 'password': self.password},
            format='json',
        )
        self.assertEqual(r.status_code, 200)
        data = envelope_data(r)
        self.assertIn('access', data)
        self.assertIn('refresh', data)
        self.assertEqual(data['user']['platform_role'], UserProfile.PLATFORM_SUPER_ADMIN)

        refresh = data['refresh']
        access = data['access']

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        r = self.client.get(f'{API}/users/me/')
        me = envelope_data(r)
        self.assertEqual(me['username'], 'api_super')

        r = self.client.patch(
            f'{API}/users/me/',
            {'display_name': '改名', 'email': 'sup@test.com'},
            format='json',
        )
        me = envelope_data(r)
        self.assertEqual(me['display_name'], '改名')

        r = self.client.post(f'{API}/auth/token/refresh/', {'refresh': refresh}, format='json')
        tok = envelope_data(r)
        self.assertIn('access', tok)

        r = self.client.post(f'{API}/auth/logout/', {}, format='json')
        self.assertEqual(envelope_data(r), {})

    def test_login_wrong_password(self):
        r = self.client.post(
            f'{API}/auth/login/',
            {'username': 'api_super', 'password': 'wrong'},
            format='json',
        )
        self.assertEqual(r.status_code, 401)


class TestProjectsRBAC(ApiIntegrationFixturesMixin, TestCase):
    def setUp(self):
        self.client = APIClient()

    def _login(self, username):
        r = self.client.post(
            f'{API}/auth/login/',
            {'username': username, 'password': self.password},
            format='json',
        )
        self.assertEqual(r.status_code, 200)
        token = r.json()['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_super_lists_all_projects(self):
        self._login('api_super')
        r = self.client.get(f'{API}/projects/')
        data = envelope_data(r)
        ids = {row['id'] for row in data['results']}
        self.assertIn(self.project.id, ids)
        self.assertIn(self.other_project.id, ids)
        # member_names 存在
        row = next(x for x in data['results'] if x['id'] == self.project.id)
        self.assertIsInstance(row.get('member_names'), list)
        self.assertEqual(row.get('my_project_role'), 'super_admin')

    def test_member_only_sees_joined_projects(self):
        self._login('api_member')
        r = self.client.get(f'{API}/projects/')
        data = envelope_data(r)
        ids = {row['id'] for row in data['results']}
        self.assertIn(self.project.id, ids)
        self.assertNotIn(self.other_project.id, ids)
        row = next(x for x in data['results'] if x['id'] == self.project.id)
        self.assertEqual(row.get('my_project_role'), 'member')

    def test_member_cannot_create_project(self):
        self._login('api_member')
        r = self.client.post(
            f'{API}/projects/',
            {
                'name': '非法项目',
                'project_admin_user_id': self.pm_u.id,
            },
            format='json',
        )
        self.assertEqual(r.status_code, 403)

    def test_super_creates_project(self):
        self._login('api_super')
        r = self.client.post(
            f'{API}/projects/',
            {
                'name': '新建 API 项目',
                'description': 'x',
                'status': 'planning',
                'project_admin_user_id': self.pm_u.id,
            },
            format='json',
        )
        self.assertEqual(r.status_code, 201)
        row = envelope_data(r)
        self.assertEqual(row['name'], '新建 API 项目')
        self.assertEqual(row['owner_id'], self.pm_u.id)
        self.assertTrue(row.get('member_names'))

    def test_project_detail_and_patch(self):
        self._login('api_pm')
        r = self.client.get(f'{API}/projects/{self.project.id}/')
        row = envelope_data(r)
        self.assertEqual(row['id'], self.project.id)
        self.assertEqual(row.get('my_project_role'), 'project_admin')

        r = self.client.patch(
            f'{API}/projects/{self.project.id}/',
            {'description': '更新描述'},
            format='json',
        )
        row = envelope_data(r)
        self.assertEqual(row['description'], '更新描述')

    def test_members_list_and_invite(self):
        self._login('api_pm')
        r = self.client.get(f'{API}/projects/{self.project.id}/members/')
        rows = envelope_data(r)
        self.assertGreaterEqual(len(rows), 2)

        r = self.client.post(
            f'{API}/projects/{self.project.id}/members/',
            {'username': self.out_u.username},
            format='json',
        )
        self.assertEqual(r.status_code, 201)

    def test_invite_candidates_list(self):
        self._login('api_pm')
        r = self.client.get(f'{API}/projects/{self.project.id}/invite-candidates/')
        self.assertEqual(r.status_code, 200)
        data = envelope_data(r)
        names = {row['username'] for row in data['results']}
        self.assertIn(self.out_u.username, names)
        self.assertNotIn('api_pm', names)

    def test_invite_candidates_member_forbidden(self):
        self._login('api_member')
        r = self.client.get(f'{API}/projects/{self.project.id}/invite-candidates/')
        self.assertEqual(r.status_code, 403)

    def test_super_delete_project(self):
        self._login('api_super')
        p = Project.objects.create(
            name='待删项目',
            owner=self.pm_u,
            status=Project.STATUS_PLANNING,
        )
        ProjectMember.objects.create(project=p, user=self.pm_u, project_role=PROJECT_ADMIN)
        r = self.client.delete(f'{API}/projects/{p.id}/')
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Project.objects.filter(pk=p.id).exists())


class TestTasksComments(ApiIntegrationFixturesMixin, TestCase):
    def setUp(self):
        self.client = APIClient()
        self._login_member()

    def _login_member(self):
        r = self.client.post(
            f'{API}/auth/login/',
            {'username': 'api_member', 'password': self.password},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {r.json()["data"]["access"]}',
        )

    def test_task_board_and_list(self):
        r = self.client.get(f'{API}/tasks/board/', {'project_id': self.project.id})
        data = envelope_data(r)
        self.assertEqual(data['project_id'], self.project.id)
        self.assertEqual(len(data['columns']), 4)

        r = self.client.get(f'{API}/tasks/', {'project_id': self.project.id})
        data = envelope_data(r)
        ids = [x['id'] for x in data['results']]
        self.assertIn(self.task.id, ids)

    def test_task_assignee_must_be_project_member(self):
        r = self.client.post(
            f'{API}/tasks/',
            {
                'project_id': self.project.id,
                'title': '非法负责人',
                'status': Task.ST_TODO,
                'priority': Task.PR_MEDIUM,
                'assignee_id': self.out_u.id,
                'due_date': '2030-06-01',
            },
            format='json',
        )
        self.assertEqual(r.status_code, 400)

    def test_task_detail_patch_delete(self):
        r = self.client.patch(
            f'{API}/tasks/{self.task.id}/',
            {'status': Task.ST_DOING},
            format='json',
        )
        row = envelope_data(r)
        self.assertEqual(row['status'], Task.ST_DOING)

        # create task in project
        r = self.client.post(
            f'{API}/tasks/',
            {
                'project_id': self.project.id,
                'title': '临时任务',
                'status': Task.ST_TODO,
                'priority': Task.PR_LOW,
                'assignee_id': self.mem_u.id,
                'due_date': '2030-12-01',
            },
            format='json',
        )
        self.assertEqual(r.status_code, 201)
        tid = envelope_data(r)['id']

        r = self.client.delete(f'{API}/tasks/{tid}/')
        self.assertEqual(r.status_code, 200)

    def test_member_activity_logs_only_self(self):
        r = self.client.get(f'{API}/activity-logs/')
        data = envelope_data(r)
        ids = {x['id'] for x in data['results']}
        self.assertNotIn(self.log.id, ids)

        r = self.client.patch(
            f'{API}/tasks/{self.task.id}/',
            {'status': Task.ST_DOING},
            format='json',
        )
        self.assertEqual(r.status_code, 200)

        r = self.client.get(f'{API}/activity-logs/')
        data = envelope_data(r)
        self.assertTrue(any('更新了任务' in x['action'] for x in data['results']))

    def test_comments_list_create(self):
        r = self.client.get(f'{API}/tasks/{self.task.id}/comments/')
        data = envelope_data(r)
        self.assertTrue(any(x['content'] == '一条评论' for x in data['results']))

        r = self.client.post(
            f'{API}/tasks/{self.task.id}/comments/',
            {'content': '第二条'},
            format='json',
        )
        self.assertEqual(r.status_code, 201)

    def test_outsider_no_access_other_project_tasks(self):
        r = self.client.post(
            f'{API}/auth/login/',
            {'username': 'api_outsider', 'password': self.password},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {r.json()["data"]["access"]}',
        )
        r = self.client.get(f'{API}/tasks/board/', {'project_id': self.project.id})
        self.assertEqual(r.status_code, 403)


class TestFilesDashboardSearchLogs(ApiIntegrationFixturesMixin, TestCase):
    def setUp(self):
        self.client = APIClient()
        r = self.client.post(
            f'{API}/auth/login/',
            {'username': 'api_pm', 'password': self.password},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {r.json()["data"]["access"]}',
        )

    def test_file_categories_and_project_files(self):
        r = self.client.get(f'{API}/files/categories/')
        rows = envelope_data(r)
        self.assertTrue(any(x['slug'] == 'api_cat' for x in rows))

        r = self.client.get(f'{API}/projects/{self.project.id}/files/')
        data = envelope_data(r)
        self.assertGreaterEqual(data['count'], 1)

    def test_file_download_delete(self):
        r = self.client.get(f'{API}/files/{self.pfile.id}/download/')
        self.assertEqual(r.status_code, 200)

        small = SimpleUploadedFile('up.txt', b'hello', content_type='text/plain')
        r = self.client.post(
            f'{API}/projects/{self.project.id}/files/upload/',
            {'file': small, 'category_id': self.cat.id},
            format='multipart',
        )
        self.assertEqual(r.status_code, 201)
        new_id = envelope_data(r)['id']

        r = self.client.delete(f'{API}/files/{new_id}/')
        self.assertEqual(r.status_code, 200)

    def test_dashboard_summary(self):
        r = self.client.get(f'{API}/dashboard/summary/')
        data = envelope_data(r)
        self.assertIn('stats', data)
        self.assertIn('recent_tasks', data)
        self.assertEqual(data.get('scope', {}).get('mode'), 'all')

        r = self.client.get(
            f'{API}/dashboard/summary/',
            {'project_id': self.project.id},
        )
        data = envelope_data(r)
        self.assertEqual(data['scope']['mode'], 'project')
        self.assertEqual(data['scope']['project']['id'], self.project.id)
        self.assertEqual(data['stats']['project_count'], 1)

    def test_global_search(self):
        r = self.client.get(f'{API}/search/', {'q': '接口'})
        data = envelope_data(r)
        self.assertTrue(data['projects'] or data['tasks'] or data['files'])

    def test_activity_logs_and_export(self):
        r = self.client.get(f'{API}/activity-logs/')
        data = envelope_data(r)
        self.assertGreaterEqual(data['count'], 1)

        r = self.client.post(
            f'{API}/activity-logs/export/',
            {'format': 'csv', 'project_id': self.project.id},
            format='json',
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'id', r.content)


class TestAdminPlatform(ApiIntegrationFixturesMixin, TestCase):
    def setUp(self):
        self.client = APIClient()

    def _login(self, username):
        r = self.client.post(
            f'{API}/auth/login/',
            {'username': username, 'password': self.password},
            format='json',
        )
        self.assertEqual(r.status_code, 200)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {r.json()["data"]["access"]}',
        )

    def test_super_admin_permission_catalog_and_users(self):
        self._login('api_super')
        r = self.client.get(f'{API}/admin/permission-catalog/')
        self.assertEqual(r.status_code, 200)
        data = envelope_data(r)
        self.assertEqual(data.get('version'), 1)
        self.assertTrue(data.get('platform_roles'))

        r = self.client.get(f'{API}/admin/users/', {'page': 1, 'page_size': 10})
        data = envelope_data(r)
        self.assertIn('results', data)
        usernames = {row['username'] for row in data['results']}
        self.assertIn('api_super', usernames)

        r = self.client.get(f'{API}/admin/users/{self.pm_u.id}/')
        row = envelope_data(r)
        self.assertEqual(row['username'], 'api_pm')
        self.assertEqual(row['platform_role'], UserProfile.PLATFORM_MEMBER)

    def test_member_forbidden_admin(self):
        self._login('api_member')
        r = self.client.get(f'{API}/admin/permission-catalog/')
        self.assertEqual(r.status_code, 403)

    def test_super_cannot_demote_self_if_only_super(self):
        self._login('api_super')
        r = self.client.patch(
            f'{API}/admin/users/{self.super_u.id}/',
            {'platform_role': UserProfile.PLATFORM_MEMBER},
            format='json',
        )
        self.assertEqual(r.status_code, 400)
        body = r.json()
        self.assertNotEqual(body.get('code'), 0)
        errs = body.get('errors') or {}
        self.assertIn('platform_role', errs)


class TestNotifications(ApiIntegrationFixturesMixin, TestCase):
    def setUp(self):
        self.client = APIClient()
        r = self.client.post(
            f'{API}/auth/login/',
            {'username': 'api_member', 'password': self.password},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {r.json()["data"]["access"]}',
        )

    def test_notifications_flow(self):
        r = self.client.get(f'{API}/notifications/')
        data = envelope_data(r)
        self.assertGreaterEqual(data['count'], 1)

        r = self.client.patch(
            f'{API}/notifications/{self.note.id}/',
            {'is_read': True},
            format='json',
        )
        row = envelope_data(r)
        self.assertTrue(row['is_read'])

        r = self.client.post(f'{API}/notifications/read-all/', {}, format='json')
        self.assertEqual(envelope_data(r), {})
