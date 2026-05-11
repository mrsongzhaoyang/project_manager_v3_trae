from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.pagination import StandardPagination
from core.utils.response import ok
from notifications.models import Notification
from notifications.serializers import NotificationSerializer


class NotificationListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        qs = Notification.objects.filter(user=self.request.user).order_by('-created_at')
        ir = self.request.query_params.get('is_read')
        if ir is not None:
            qs = qs.filter(is_read=(ir.lower() in ('1', 'true', 'yes')))
        return qs

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            ser = self.get_serializer(page, many=True)
            p = self.paginator
            return Response(
                ok({
                    'count': p.page.paginator.count,
                    'next': p.get_next_link(),
                    'previous': p.get_previous_link(),
                    'results': ser.data,
                }),
            )
        ser = self.get_serializer(queryset, many=True)
        return Response(ok({'count': queryset.count(), 'next': None, 'previous': None, 'results': ser.data}))


class NotificationDetailView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer
    http_method_names = ['patch']

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


class NotificationReadAllView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response(ok({}, message='已全部标记已读'))
