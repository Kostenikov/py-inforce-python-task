from rest_framework import serializers
from restaurants.serializers import MenuItemReturnSerializer
from restaurants.models import Menu


class VotingResultsSerializer(serializers.ModelSerializer):
    items = MenuItemReturnSerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    votes = serializers.IntegerField(source="votes_count", read_only=True)

    class Meta:
        model = Menu
        fields = ["id", "restaurant", "restaurant_name", "date", "votes", "items"]
