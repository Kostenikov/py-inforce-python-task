from django.conf import settings
from django.db import models
from restaurants.models import Menu


class Vote(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes")
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name="votes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "menu"], name="unique_user_menu_vote"),
        ]

    def __str__(self):
        return f"User {self.user.get_full_name()} voted for {self.menu.restaurant.name})"
