from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, IsAdminUser

from accounts.serializers import ManageUserSerializer, UserSerializer
from core.serializers import ErrorDetailSerializer


@extend_schema(
    request=UserSerializer,
    responses={
        201: UserSerializer,
        400: OpenApiResponse(
            description="Validation error",
            response=OpenApiTypes.OBJECT,
            examples=[
                OpenApiExample(
                    name="Email exists",
                    value={"email": ["user with this email address already exists."]},
                    status_codes=["400"],
                    response_only=True,
                ),
                OpenApiExample(
                    name="Restaurant required",
                    value={"restaurant": ["Restaurant must be provided for service accounts."]},
                    status_codes=["400"],
                    response_only=True,
                ),
            ],
        ),
        403: OpenApiResponse(
            description="Forbidden",
            response=ErrorDetailSerializer,
            examples=[
                OpenApiExample(
                    name="Forbidden",
                    value={"detail": "You do not have permission to perform this action."},
                    status_codes=["403"],
                    response_only=True,
                )
            ],
        ),
    },
    description="Creating new user",
)
class CreateUserView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = (IsAdminUser,)


class ManageUserView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return ManageUserSerializer
        return UserSerializer

    def get_object(self):
        return self.request.user
