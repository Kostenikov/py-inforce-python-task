from django.utils import timezone
from django.db.models import Count
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from core.serializers import ErrorDetailSerializer
from restaurants.models import Menu
from votes.serializers import VotingResultsSerializer


@extend_schema(
    responses={
        200: OpenApiResponse(
            description="Voting results for today",
            response=VotingResultsSerializer(many=True),
            examples=[
                OpenApiExample(
                    name="Voting results",
                    value=[
                        {
                            "id": 2,
                            "restaurant": 1,
                            "restaurant_name": "Pizza House",
                            "date": "2026-01-31",
                            "votes": 2,
                            "items": [
                                {"id": 25, "name": "Borscht", "price": "120.00", "description": ""},
                                {"id": 26, "name": "Varenyky", "price": "150.00", "description": ""},
                            ],
                        },
                    ],
                )
            ],
        ),
        401: OpenApiResponse(
            description="Unauthorized",
            response=ErrorDetailSerializer,
            examples=[
                OpenApiExample(
                    name="Unauthorized",
                    value={"detail": "Authentication credentials were not provided."},
                )
            ],
        ),
    },
    description="Returns voting results for the current day ordered by votes count",
)
class VotingResultsView(ListAPIView):
    """
    GET /api/voting-results/
    Returns voting result for current day.
    """

    permission_classes = [IsAuthenticated]
    serializer_class = VotingResultsSerializer

    def get_queryset(self):
        date = timezone.localdate()
        return (
            Menu.objects.filter(date=date)
            .annotate(votes_count=Count("votes"))
            .select_related("restaurant")
            .prefetch_related("items")
            .order_by("-votes_count")
        )
