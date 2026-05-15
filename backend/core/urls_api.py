"""API v1 路由 —— 与 api-documentation.md 对齐。"""
from django.urls import path

from accounts.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
    RegisterView,
    TokenRefreshWrappedView,
    UserMeView,
)
from accounts.views_admin import (
    AdminPermissionCatalogView,
    AdminUserDetailPatchView,
    AdminUserListView,
)
from auditlog.views_api import ActivityLogExportView, ActivityLogListView
from core.views_dashboard import DashboardSummaryView
from core.views_search import GlobalSearchView
from notifications.views_api import (
    NotificationDetailView,
    NotificationListView,
    NotificationReadAllView,
)
from pm_files.views_api import (
    FileCategoryListView,
    ProjectFileDeleteView,
    ProjectFileDownloadView,
    ProjectFileListView,
    ProjectFileUploadView,
)
from projects.views_api import (
    ProjectDetailView,
    ProjectInviteCandidatesView,
    ProjectListCreateView,
    ProjectMemberDestroyView,
    ProjectMemberListCreateView,
)
from tasks.views_api import (
    TaskBoardView,
    TaskCommentListCreateView,
    TaskDetailView,
    TaskExportCsvView,
    TaskListCreateView,
)

urlpatterns = [
    path('auth/register/', RegisterView.as_view()),
    path('auth/login/', LoginView.as_view()),
    path('auth/logout/', LogoutView.as_view()),
    path('auth/token/refresh/', TokenRefreshWrappedView.as_view()),
    path('auth/password/change/', PasswordChangeView.as_view()),
    path('users/me/', UserMeView.as_view()),
    path('admin/permission-catalog/', AdminPermissionCatalogView.as_view()),
    path('admin/users/', AdminUserListView.as_view()),
    path('admin/users/<int:pk>/', AdminUserDetailPatchView.as_view()),
    path('dashboard/summary/', DashboardSummaryView.as_view()),
    path('projects/', ProjectListCreateView.as_view()),
    path('projects/<int:pk>/', ProjectDetailView.as_view()),
    path('projects/<int:project_id>/invite-candidates/', ProjectInviteCandidatesView.as_view()),
    path('projects/<int:project_id>/members/', ProjectMemberListCreateView.as_view()),
    path('projects/<int:project_id>/members/<int:member_id>/', ProjectMemberDestroyView.as_view()),
    path('tasks/board/', TaskBoardView.as_view()),
    path('tasks/export/', TaskExportCsvView.as_view()),
    path('tasks/', TaskListCreateView.as_view()),
    path('tasks/<int:pk>/', TaskDetailView.as_view()),
    path('tasks/<int:task_id>/comments/', TaskCommentListCreateView.as_view()),
    path('files/categories/', FileCategoryListView.as_view()),
    path('projects/<int:project_id>/files/', ProjectFileListView.as_view()),
    path('projects/<int:project_id>/files/upload/', ProjectFileUploadView.as_view()),
    path('files/<int:pk>/download/', ProjectFileDownloadView.as_view()),
    path('files/<int:pk>/', ProjectFileDeleteView.as_view()),
    path('activity-logs/', ActivityLogListView.as_view()),
    path('activity-logs/export/', ActivityLogExportView.as_view()),
    path('notifications/', NotificationListView.as_view()),
    path('notifications/read-all/', NotificationReadAllView.as_view()),
    path('notifications/<int:pk>/', NotificationDetailView.as_view()),
    path('search/', GlobalSearchView.as_view()),
]
