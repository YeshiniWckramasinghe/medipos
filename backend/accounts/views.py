from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import RetrieveAPIView
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import User
from .permissions import IsAdmin
from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    StaffSerializer,
    UserSerializer,
)


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


class MeView(RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return Response({"detail": "Password changed."})


class UserViewSet(viewsets.ModelViewSet):
    """Staff management. Admin only. Users are deactivated, never deleted."""

    queryset = User.objects.all().order_by("id")
    serializer_class = StaffSerializer
    permission_classes = [IsAdmin]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def perform_update(self, serializer):
        user = self.get_object()
        data = serializer.validated_data
        if user == self.request.user and (
            data.get("is_active") is False or data.get("role", user.role) != user.role
        ):
            raise PermissionDenied(
                "You cannot deactivate yourself or change your own role."
            )
        serializer.save()