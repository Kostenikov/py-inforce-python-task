from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils.translation import gettext as _
from rest_framework import serializers

from restaurants.models import Restaurant

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
        style={"input_type": "password"},
        label=_("Password"),
    )
    is_service_account = serializers.BooleanField(required=False)
    restaurant = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "password",
            "is_staff",
            "is_service_account",
            "restaurant",
        )
        read_only_fields = ("id", "is_staff")

    def validate_restaurant(self, value):
        if value is None:
            return None
        try:
            return Restaurant.objects.get(pk=value)
        except Restaurant.DoesNotExist:
            raise serializers.ValidationError(_("Restaurant does not exist."))

    def create(self, validated_data):
        request = self.context.get("request", None)
        is_service = validated_data.pop("is_service_account", False)
        restaurant = validated_data.pop("restaurant", None)

        if is_service:
            if not restaurant:
                raise serializers.ValidationError(
                    {"restaurant": _("Restaurant must be provided for service accounts.")}
                )

        user = User.objects.create_user(**validated_data)

        if request and getattr(request.user, "is_staff", False) and is_service:
            user.is_service_account = True
            user.restaurant = restaurant
            user.save(update_fields=["is_service_account", "restaurant"])

        return user


class ManageUserSerializer(UserSerializer):
    current_password = serializers.CharField(
        write_only=True,
        required=False,
        style={"input_type": "password"},
        label=_("Current password"),
    )
    new_password = serializers.CharField(
        write_only=True,
        required=False,
        validators=[validate_password],
        style={"input_type": "password"},
        label=_("New password"),
    )

    class Meta:
        model = User
        fields = (
            "id",
            "first_name",
            "last_name",
            "current_password",
            "new_password",
        )
        read_only_fields = ("id", "is_staff")

    def validate(self, attrs):
        """
        Confirm old password when user want to change it.
        """
        user = self.instance
        current_password = attrs.get("current_password")
        new_password = attrs.get("new_password")

        if new_password and not current_password:
            raise serializers.ValidationError({"current_password": "You must provide the current password."})

        if current_password and not user.check_password(current_password):
            raise serializers.ValidationError({"current_password": "Current password is not correct."})

        return attrs

    def update(self, instance, validated_data):
        first_name = validated_data.pop("first_name", instance.first_name)
        last_name = validated_data.pop("last_name", instance.last_name)
        new_password = validated_data.pop("new_password", None)

        instance.first_name = first_name
        instance.last_name = last_name

        if new_password:
            instance.set_password(new_password)

        instance.save()

        return instance


class UserListSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        fields = ("id", "email")


class UserDetailSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        fields = ("id", "email", "full_name")
