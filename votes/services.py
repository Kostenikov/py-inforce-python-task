from django.conf import settings
from django.db import transaction
from django.utils import timezone
from restaurants.models import Menu
from votes.models import Vote
from rest_framework.exceptions import ValidationError


def vote_for_menu(user, menu_id):
    """
    User vote for menu_id.
    Check voting deadline for today's menu, configuring by changing VOTING_ALLOWED_TO variable in settings.
    If user selects a different menu than previously voted, transfer the vote to the new menu.
    If user selects the same menu they already voted for, just notify user instead of updating the record.
    """
    menu = Menu.objects.select_related("restaurant").get(pk=menu_id)
    time_now = timezone.localtime()

    voting_end_time = time_now.replace(hour=settings.VOTING_ALLOWED_TO, minute=0, second=0, microsecond=0)
    if time_now > voting_end_time:
        raise ValidationError("Voting is closed for today.")

    with transaction.atomic():
        existing_vote = Vote.objects.select_for_update().filter(user=user, menu__date=menu.date).first()
        if existing_vote:
            if existing_vote.menu_id == menu.id:
                raise ValidationError("You have already voted for this menu.")
            else:
                existing_vote.menu = menu
                existing_vote.save(update_fields=["menu", "updated_at"])
                return existing_vote
        else:
            vote = Vote.objects.create(user=user, menu=menu)
            return vote
