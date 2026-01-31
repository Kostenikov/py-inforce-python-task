import pytest
from rest_framework.test import APIClient
from django.utils import timezone
from restaurants.models import Restaurant, Menu
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
def test_vote_response_minimal_for_old_build():
    restaurant = Restaurant.objects.create(name="Restaurant1")
    today = timezone.localdate()
    Menu.objects.create(restaurant=restaurant, date=today)
    user = User.objects.create_user(email="user@example.com", password="strongpassword")
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.post(f"/api/restaurants/{restaurant.id}/vote/", HTTP_X_APP_BUILD="100")
    assert response.status_code == 201
    assert response.json().get("status") == "ok"

@pytest.mark.django_db
def test_vote_response_detailed_for_new_build():
    restaurant = Restaurant.objects.create(name="Restaurant2")
    today = timezone.localdate()
    menu = Menu.objects.create(restaurant=restaurant, date=today)
    user = User.objects.create_user(email="user2@example.com", password="strongpassword")
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(f"/api/restaurants/{restaurant.id}/vote/", HTTP_X_APP_BUILD="200")
    assert response.status_code == 201
    data = response.json()
    assert "id" in data and data["menu"] == menu.id