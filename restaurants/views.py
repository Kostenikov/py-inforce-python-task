from datetime import datetime
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status, viewsets
from django.utils import timezone
from drf_spectacular.utils import OpenApiResponse, OpenApiTypes, extend_schema, OpenApiParameter, OpenApiExample

from core.versioning import get_capabilities
from restaurants.serializers import RestaurantSerializer, MenuCreateSerializer, MenuReturnSerializer
from restaurants.models import Menu, Restaurant
from restaurants.permissions import IsStaffOrAuthenticatedReadOnly, IsServiceAccountOrReadOnly
from votes.services import vote_for_menu
from core.serializers import ErrorDetailSerializer


class RestaurantViewSet(viewsets.ModelViewSet):
    queryset = Restaurant.objects.all()
    serializer_class = RestaurantSerializer
    permission_classes = [IsStaffOrAuthenticatedReadOnly]

    @extend_schema(
        request=MenuCreateSerializer,
        responses={
            200: MenuReturnSerializer,
            201: MenuReturnSerializer,
            403: OpenApiResponse(
                description="Forbidden",
                response=ErrorDetailSerializer,
                examples=[
                    OpenApiExample(
                        name="Forbidden",
                        value={"detail": "Service account not allowed for this restaurant."},
                    )
                ],
            ),
            404: OpenApiResponse(
                description="Menu not found",
                response=ErrorDetailSerializer,
                examples=[
                    OpenApiExample(
                        name="Menu not found",
                        value={"detail": "Menu not found for the given date."},
                    )
                ],
            ),
        },
        parameters=[
            OpenApiParameter(
                name="date",
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY,
                description="Menu date in format YYYY-MM-DD (GET only)",
            )
        ],
        examples=[
            OpenApiExample(
                name="Create menu (valid request)",
                summary="Example of menu creation request",
                value={
                    "date": "2026-01-31",
                    "items": [
                        {"name": "Borscht", "price": "120.00"},
                        {"name": "Varenyky", "price": "150.00"},
                    ],
                },
                request_only=True,
            ),
        ],
    )
    @action(
        detail=True,
        methods=["get", "post"],
        url_path="menu",
        permission_classes=[IsServiceAccountOrReadOnly],
    )
    def menu(self, request, pk=None):
        """
        Methods:
            - POST:
                Allows a service account to upload a menu for its own restaurant.
                Only service accounts linked to the restaurant are permitted.
            - GET:
                Allows any account to view the menu.
                Read-only access for non-service accounts.

        Query Parameters:
            - date=YYYY-MM-DD:
                Optional. Retrieve the menu for a specific day.
                If omitted, the current day's menu is returned.
        """
        if request.method == "POST":
            if getattr(request.user, "is_service_account", False):
                if request.user.restaurant_id != int(pk):
                    return Response(
                        {"detail": "Service account not allowed for this restaurant."},
                        status=status.HTTP_403_FORBIDDEN,
                    )
            data = request.data.copy()
            data["restaurant"] = pk
            serializer = MenuCreateSerializer(data=data, context={"request": request})
            serializer.is_valid(raise_exception=True)
            menu = serializer.save()
            response = MenuReturnSerializer(menu, context={"request": request})
            return Response(response.data, status=status.HTTP_201_CREATED)

        date_str = request.query_params.get("date")
        if date_str:
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                return Response(
                    {"detail": "Invalid date format. Use YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            date = timezone.localdate()

        try:
            menu = Menu.objects.prefetch_related("items").get(restaurant_id=pk, date=date)
        except Menu.DoesNotExist:
            return Response({"detail": "Menu not found for the given date."}, status=status.HTTP_404_NOT_FOUND)

        response = MenuReturnSerializer(menu, context={"request": request})
        return Response(response.data)

    @extend_schema(
        request=None,
        responses={
            201: OpenApiResponse(
                description="Vote created",
            ),
            400: OpenApiResponse(
                description="Validation error",
            ),
            403: OpenApiResponse(
                description="Forbidden",
                response=ErrorDetailSerializer,
                examples=[
                    OpenApiExample(
                        name="Service account cannot vote",
                        value={"detail": "Service accounts cannot vote."},
                    )
                ],
            ),
            404: OpenApiResponse(
                description="Menu not found",
                response=ErrorDetailSerializer,
                examples=[
                    OpenApiExample(
                        name="Menu not found",
                        value={"detail": "Menu for today not found for this restaurant."},
                    )
                ],
            ),
        },
        description="Vote for today's restaurant menu",
    )
    @action(detail=True, methods=["post"], url_path="vote", permission_classes=[IsAuthenticated])
    def vote(self, request, pk=None):
        """
        POST /api/restaurants/{pk}/vote/
        Voting only for today restaurant pk.
        Voting end time can be configured by changing VOTING_ALLOWED_TO variable in base settings.
        """
        user = request.user

        if getattr(user, "is_service_account", False):
            return Response({"detail": "Service accounts cannot vote."}, status=status.HTTP_403_FORBIDDEN)

        today = timezone.localdate()
        try:
            menu = Menu.objects.get(restaurant_id=pk, date=today)
        except Menu.DoesNotExist:
            return Response(
                {"detail": "Menu for today not found for this restaurant."}, status=status.HTTP_404_NOT_FOUND
            )

        try:
            vote = vote_for_menu(user=user, menu_id=menu.id)
        except ValidationError as e:
            return Response({"detail": e.detail}, status=status.HTTP_400_BAD_REQUEST)

        caps = get_capabilities(request)
        if caps.get("vote_response") == "minimal":
            return Response({"status": "ok"}, status=status.HTTP_201_CREATED)
        return Response({"id": vote.id, "menu": vote.menu_id, "user": vote.user_id}, status=status.HTTP_201_CREATED)
