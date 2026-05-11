from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='userprofile',
            name='platform_role',
            field=models.CharField(
                choices=[('super_admin', '超级管理员'), ('member', '普通用户')],
                db_index=True,
                default='member',
                max_length=32,
                verbose_name='平台角色',
            ),
        ),
    ]
