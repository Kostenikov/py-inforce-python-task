from django.utils import timezone
from django.db.models import Count
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from restaurants.models import Menu
from votes.serializers import VotingResultsSerializer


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
