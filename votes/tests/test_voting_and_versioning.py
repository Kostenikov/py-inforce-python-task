import pytest
from datetime import datetime
from rest_framework.test import APIClient
from django.utils import timezone
from restaurants.models import Restaurant, Menu
from django.contrib.auth import get_user_model

VOTING_RESULTS_URL = "/api/voting-results/"

User = get_user_model()


@pytest.mark.django_db
def test_vote_response_minimal_for_old_build(monkeypatch):
    fake_date = timezone.make_aware(datetime(2026, 1, 31, 11, 0, 0))
    monkeypatch.setattr(timezone, "now", lambda: fake_date)

    restaurant = Restaurant.objects.create(name="Restaurant1")
    today = timezone.localdate()
    Menu.objects.create(restaurant=restaurant, date=today)
    user = User.objects.create_user(email="user@example.com", password="strongpassword")
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.post(f"/api/restaurants/{restaurant.id}/vote/", HTTP_X_APP_BUILD="100")
    assert response.status_code == 201, response.json()
    assert response.json().get("status") == "ok"


@pytest.mark.django_db
def test_vote_response_detailed_for_new_build(monkeypatch):
    fake_date = timezone.make_aware(datetime(2026, 1, 31, 11, 30, 0))
    monkeypatch.setattr(timezone, "now", lambda: fake_date)

    restaurant = Restaurant.objects.create(name="Restaurant2")
    today = timezone.localdate()
    menu = Menu.objects.create(restaurant=restaurant, date=today)
    user = User.objects.create_user(email="user2@example.com", password="strongpassword")
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.post(f"/api/restaurants/{restaurant.id}/vote/", HTTP_X_APP_BUILD="200")
    assert response.status_code == 201, response.json()
    data = response.json()
    assert "id" in data and data["menu"] == menu.id


@pytest.mark.django_db
def test_vote_closed_after_noon_returns_400(monkeypatch):
    fake_date = timezone.make_aware(datetime(2026, 1, 31, 13, 0, 0))
    monkeypatch.setattr(timezone, "now", lambda: fake_date)

    restaurant = Restaurant.objects.create(name="Restaurant3")
    today = timezone.localdate()
    Menu.objects.create(restaurant=restaurant, date=today)
    user = User.objects.create_user(email="user3@example.com", password="strongpassword")
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.post(f"/api/restaurants/{restaurant.id}/vote/", HTTP_X_APP_BUILD="200")
    assert response.status_code == 400, response.json()
    body = response.json()
    assert "detail" in body and "Voting is closed" in str(body["detail"])


@pytest.mark.django_db
def test_voting_results_order_and_fields(monkeypatch):
    fake_date = timezone.make_aware(datetime(2026, 1, 31, 11, 0, 0))
    monkeypatch.setattr(timezone, "now", lambda: fake_date)

    today = timezone.localdate()
    first_restaurant = Restaurant.objects.create(name="Alpha")
    second_restaurant = Restaurant.objects.create(name="Beta")

    menu1 = Menu.objects.create(restaurant=first_restaurant, date=today)
    menu2 = Menu.objects.create(restaurant=second_restaurant, date=today)

    menu1.items.create(name="Dish A1", price="100.00", description="A1")
    menu1.items.create(name="Dish A2", price="120.00", description="A2")
    menu2.items.create(name="Dish B1", price="90.00", description="B1")

    client = APIClient()

    user1 = User.objects.create_user(email="u1@example.com", password="pw1")
    client.force_authenticate(user=user1)
    response = client.post(f"/api/restaurants/{first_restaurant.id}/vote/", HTTP_X_APP_BUILD="200")
    assert response.status_code == 201, response.json()

    user2 = User.objects.create_user(email="u2@example.com", password="pw2")
    client.force_authenticate(user=user2)
    response = client.post(f"/api/restaurants/{first_restaurant.id}/vote/", HTTP_X_APP_BUILD="200")
    assert response.status_code == 201, response.json()

    user3 = User.objects.create_user(email="u3@example.com", password="pw3")
    client.force_authenticate(user=user3)
    response = client.post(f"/api/restaurants/{second_restaurant.id}/vote/", HTTP_X_APP_BUILD="200")
    assert response.status_code == 201, response.json()

    client.force_authenticate(user=user1)
    response = client.get(VOTING_RESULTS_URL)
    assert response.status_code == 200, response.json()

    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2

    first = data[0]
    assert first["restaurant"] == first_restaurant.id
    assert first["votes"] == 2
    assert first["restaurant_name"] == first_restaurant.name
    assert isinstance(first["items"], list)
    item = first["items"][0]
    assert "id" in item and "name" in item and "price" in item and "description" in item

    second = data[1]
    assert second["restaurant"] == second_restaurant.id
    assert second["votes"] == 1
    assert second["restaurant_name"] == second_restaurant.name
