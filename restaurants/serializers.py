from rest_framework import serializers
from restaurants.models import Menu, MenuItem, Restaurant
from django.utils import timezone
from restaurants.services import create_or_replace_menu


class RestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ["id", "name", "address", "created_at"]
        read_only_fields = ["id", "created_at"]


class MenuItemSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    description = serializers.CharField(allow_blank=True, required=False)


class MenuCreateSerializer(serializers.Serializer):
    restaurant = serializers.PrimaryKeyRelatedField(queryset=Restaurant.objects.all())
    date = serializers.DateField(required=False)
    items = MenuItemSerializer(many=True)

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("Menu must contain at least one item.")
        names = [item["name"].strip().lower() for item in value]
        if len(names) != len(set(names)):
            raise serializers.ValidationError("Duplicate item names in menu.")
        return value

    def create(self, validated_data):
        request = self.context.get("request")
        created_by = getattr(request, "user", None)
        date = validated_data.get("date") or timezone.localdate()
        return create_or_replace_menu(
            restaurant=validated_data["restaurant"],
            date=date,
            items_data=validated_data["items"],
            created_by=created_by,
        )


class MenuItemReturnSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = ["id", "name", "price", "description"]


class MenuReturnSerializer(serializers.ModelSerializer):
    items = MenuItemReturnSerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = Menu
        fields = ["id", "restaurant", "restaurant_name", "date", "created_by", "updated_at", "items"]
