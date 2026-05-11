from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import UserProfile


class Command(BaseCommand):
    help = '将指定用户设为平台超级管理员（platform_role=super_admin）'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='用户名')

    def handle(self, *args, **options):
        username = options['username']
        user = User.objects.filter(username=username).first()
        if not user:
            self.stderr.write(self.style.ERROR(f'用户不存在: {username}'))
            return
        prof = user.profile
        prof.platform_role = UserProfile.PLATFORM_SUPER_ADMIN
        prof.save(update_fields=['platform_role'])
        self.stdout.write(self.style.SUCCESS(f'已设为超级管理员: {username}'))
