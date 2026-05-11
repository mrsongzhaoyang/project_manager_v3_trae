from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from core.views_hints import spa_frontend_hint

urlpatterns = [
    # 勿在浏览器直接打开 8000 端口访问「登录页」——那是前端路由；此处避免误以为后端坏了
    path('', spa_frontend_hint),
    path('login/', spa_frontend_hint),
    path('register/', spa_frontend_hint),
    path('admin/', admin.site.urls),
    # 业务 API 唯一前缀（与 api-documentation.md 一致）；不提供无版本号 /api/
    path('api/v1/', include('core.urls_api')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
