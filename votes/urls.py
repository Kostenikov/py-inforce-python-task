from django.urls import path
from votes.views import VotingResultsView

app_name = "votes"

urlpatterns = [
    path("voting-results/", VotingResultsView.as_view(), name="voting-results"),
]
