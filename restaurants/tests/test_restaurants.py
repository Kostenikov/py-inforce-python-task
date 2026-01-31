import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from datetime import date
from restaurants.models import Restaurant, Menu
from django.contrib.auth import get_user_model

User = get_user_model()

RESTAURANTS_URL = "/api/restaurants/"
TOKEN_URL = "/api/accounts/token/"


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def staff_user(db):
    return User.objects.create_superuser(email="admin@example.com", password="adminpass")


@pytest.fixture
def normal_user(db):
    return User.objects.create_user(email="user@example.com", password="userpass")


@pytest.fixture
def restaurant(db):
    return Restaurant.objects.create(name="Pizza House", address="Test Address")


@pytest.fixture
def other_restaurant(db):
    return Restaurant.objects.create(name="Other", address="Test Address")


@pytest.fixture
def service_account(db, restaurant):
    return User.objects.create_user(
        email="svc@example.com",
        password="svcpass",
        is_service_account=True,
        restaurant=restaurant,
    )


@pytest.fixture
def service_account_other(db, other_restaurant):
    return User.objects.create_user(
        email="svc2@example.com",
        password="svc2pass",
        is_service_account=True,
        restaurant=other_restaurant,
    )


@pytest.mark.django_db
def test_admin_can_create_restaurant(api_client, staff_user):
    api_client.force_authenticate(user=staff_user)
    payload = {"name": "Test Restaurant", "address": "Test Address"}
    response = api_client.post(RESTAURANTS_URL, payload, format="json")
    assert response.status_code == 201, response.json()
    data = response.json()
    assert data["name"] == payload["name"]
    assert "id" in data


@pytest.mark.django_db
def test_non_staff_cannot_create_restaurant(api_client, normal_user):
    api_client.force_authenticate(user=normal_user)
    payload = {"name": "Test Restaurant", "address": "Test Address"}
    response = api_client.post(RESTAURANTS_URL, payload, format="json")
    assert response.status_code in (403, 401)


@pytest.mark.django_db
def test_unauthenticated_cannot_create_restaurant(api_client):
    payload = {"name": "Test Restaurant", "address": "Test Address"}
    response = api_client.post(RESTAURANTS_URL, payload, format="json")
    assert response.status_code == 401


@pytest.mark.django_db
def test_service_account_can_upload_menu_for_own_restaurant(api_client, service_account, restaurant):
    api_client.force_authenticate(user=service_account)
    url = f"/api/restaurants/{restaurant.id}/menu/"
    payload = {
        "date": str(timezone.localdate()),
        "items": [
            {"name": "Borscht", "price": "120.00", "description": "tasty"},
            {"name": "Varenyky", "price": "150.00", "description": ""},
        ],
    }
    response = api_client.post(url, payload, format="json")
    assert response.status_code == 201, response.json()
    data = response.json()
    assert data["restaurant"] == restaurant.id
    assert isinstance(data["items"], list)
    assert len(data["items"]) == 2


@pytest.mark.django_db
def test_service_account_cannot_upload_menu_for_other_restaurant(api_client, service_account_other, restaurant):
    api_client.force_authenticate(user=service_account_other)
    url = f"/api/restaurants/{restaurant.id}/menu/"
    payload = {
        "date": str(timezone.localdate()),
        "items": [{"name": "Dish", "price": "50.00"}],
    }
    response = api_client.post(url, payload, format="json")
    assert response.status_code == 403
    body = response.json()
    assert body.get("detail") == "Service account not allowed for this restaurant."


@pytest.mark.django_db
def test_non_service_user_cannot_upload_menu(api_client, normal_user, restaurant):
    api_client.force_authenticate(user=normal_user)
    url = f"/api/restaurants/{restaurant.id}/menu/"
    payload = {
        "date": str(timezone.localdate()),
        "items": [{"name": "Dish", "price": "50.00"}],
    }
    response = api_client.post(url, payload, format="json")
    assert response.status_code in (403, 401)


@pytest.mark.django_db
def test_unauthenticated_cannot_upload_menu(api_client, restaurant):
    url = f"/api/restaurants/{restaurant.id}/menu/"
    payload = {
        "date": str(timezone.localdate()),
        "items": [{"name": "Dish", "price": "50.00"}],
    }
    response = api_client.post(url, payload, format="json")
    assert response.status_code == 401


@pytest.mark.django_db
def test_upload_menu_rejects_empty_items(api_client, service_account, restaurant):
    api_client.force_authenticate(user=service_account)
    url = f"/api/restaurants/{restaurant.id}/menu/"
    payload = {"date": str(timezone.localdate()), "items": []}
    response = api_client.post(url, payload, format="json")
    assert response.status_code == 400
    body = response.json()
    assert any("Menu must contain at least one item" in str(value) for value in body.values())


@pytest.mark.django_db
def test_upload_menu_rejects_duplicate_item_names(api_client, service_account, restaurant):
    api_client.force_authenticate(user=service_account)
    url = f"/api/restaurants/{restaurant.id}/menu/"
    payload = {
        "date": str(timezone.localdate()),
        "items": [
            {"name": "Dish", "price": "10.00"},
            {"name": "dish", "price": "12.00"},
        ],
    }
    response = api_client.post(url, payload, format="json")
    assert response.status_code == 400
    body = response.json()
    assert any("Duplicate item names" in str(value) for value in body.values())


@pytest.mark.django_db
def test_authenticated_user_can_view_menu(api_client, normal_user, restaurant):
    today = timezone.localdate()
    menu = Menu.objects.create(restaurant=restaurant, date=today)
    menu.items.create(name="A", price="10.00")
    menu.items.create(name="B", price="20.00")

    api_client.force_authenticate(user=normal_user)
    url = f"/api/restaurants/{restaurant.id}/menu/"
    response = api_client.get(url)
    assert response.status_code == 200, response.json()
    data = response.json()
    assert data["restaurant"] == restaurant.id
    assert data["restaurant_name"] == restaurant.name
    assert isinstance(data["items"], list)
    assert len(data["items"]) == 2


@pytest.mark.django_db
def test_unauthenticated_cannot_view_menu(api_client, restaurant):
    url = f"/api/restaurants/{restaurant.id}/menu/"
    response = api_client.get(url)
    assert response.status_code == 401


@pytest.mark.django_db
def test_get_menu_with_date_query_param(api_client, normal_user, restaurant):
    some_date = date(2026, 1, 31)
    menu = Menu.objects.create(restaurant=restaurant, date=some_date)
    menu.items.create(name="X", price="5.00")

    api_client.force_authenticate(user=normal_user)
    url = f"/api/restaurants/{restaurant.id}/menu/?date={some_date.isoformat()}"
    response = api_client.get(url)
    assert response.status_code == 200, response.json()
    data = response.json()
    assert data["date"] == some_date.isoformat()


@pytest.mark.django_db
def test_get_menu_invalid_date_format_returns_400(api_client, normal_user, restaurant):
    api_client.force_authenticate(user=normal_user)
    url = f"/api/restaurants/{restaurant.id}/menu/?date=not-a-date"
    response = api_client.get(url)
    assert response.status_code == 400
    body = response.json()
    assert "Invalid date format" in str(body.get("detail", "") or body)


@pytest.mark.django_db
def test_get_menu_not_found_returns_404(api_client, normal_user, restaurant):
    api_client.force_authenticate(user=normal_user)
    url = f"/api/restaurants/{restaurant.id}/menu/"
    response = api_client.get(url)
    assert response.status_code == 404
    body = response.json()
    assert "Menu not found" in str(body.get("detail", "") or body)
