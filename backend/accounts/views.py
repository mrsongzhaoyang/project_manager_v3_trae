from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

from accounts.serializers import (
    CustomTokenObtainPairSerializer,
    PasswordChangeSerializer,
    RegisterSerializer,
    UserMeSerializer,
    UserMeUpdateSerializer,
)
from core.utils.response import ok


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = RegisterSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = ser.save()
        return Response(
            ok({'user': UserMeSerializer(user).data}, message='注册成功'),
            status=201,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = CustomTokenObtainPairSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        return Response(ok(ser.validated_data))


class UserMeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(ok(UserMeSerializer(request.user).data))

    def patch(self, request):
        ser = UserMeUpdateSerializer(data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.update(request.user, ser.validated_data)
        request.user.refresh_from_db()
        return Response(ok(UserMeSerializer(request.user).data))


class LogoutView(APIView):
    """前端丢弃令牌即可；此处占位返回成功。"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response(ok({}, message='已登出'))


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        ser = PasswordChangeSerializer(data=request.data, context={'request': request})
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ok({}, message='密码已更新'))


class TokenRefreshWrappedView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = TokenRefreshSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        return Response(ok({'access': ser.validated_data['access']}))
