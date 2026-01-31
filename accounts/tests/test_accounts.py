import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from restaurants.models import Restaurant

User = get_user_model()

REGISTER_URL = "/api/accounts/register/"
ME_URL = "/api/accounts/me/"
TOKEN_URL = "/api/accounts/token/"


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def restaurant(db):
    return Restaurant.objects.create(name="Pizza House")


@pytest.fixture
def user(db):
    return User.objects.create_user(email="user@example.com", password="password123")


@pytest.fixture
def staff_user(db):
    return User.objects.create_superuser(email="admin@example.com", password="adminpass")


@pytest.fixture
def auth_jwt_client(api_client, user):
    response = api_client.post(TOKEN_URL, {"email": user.email, "password": "password123"}, format="json")
    assert response.status_code == 200, f"Token obtain failed for user: {response.status_code} {response.content}"
    access = response.json().get("access")
    assert access, "No access token in response"
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    return api_client


@pytest.fixture
def staff_jwt_client(api_client, staff_user):
    response = api_client.post(TOKEN_URL, {"email": staff_user.email, "password": "adminpass"}, format="json")
    assert response.status_code == 200, f"Token obtain failed for staff: {response.status_code} {response.content}"
    access = response.json().get("access")
    assert access, "No access token in response"
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    return api_client


@pytest.mark.django_db
def test_register_user_success(staff_jwt_client):
    payload = {
        "email": "newuser@example.com",
        "first_name": "First",
        "last_name": "Last",
        "password": "StrongPass123!",
        "is_service_account": False,
        "restaurant": None,
    }
    response = staff_jwt_client.post(REGISTER_URL, payload, format="json")
    assert response.status_code == 201, response.content
    data = response.json()
    assert data["email"] == payload["email"]
    assert "id" in data
    assert "password" not in data
    assert User.objects.filter(email=payload["email"]).exists()


@pytest.mark.django_db
def test_register_duplicate_email_returns_400(staff_jwt_client, user):
    payload = {
        "email": user.email,
        "password": "AnotherPass123!",
    }
    response = staff_jwt_client.post(REGISTER_URL, payload, format="json")
    assert response.status_code == 400
    body = response.json()
    assert "email" in body


@pytest.mark.django_db
def test_register_service_account_requires_restaurant(staff_jwt_client):
    payload = {
        "email": "svc@example.com",
        "password": "SvcPass123!",
        "is_service_account": True,
        "restaurant": None,
    }
    response = staff_jwt_client.post(REGISTER_URL, payload, format="json")
    assert response.status_code == 400
    body = response.json()
    assert "restaurant" in body


@pytest.mark.django_db
def test_admin_can_create_service_account_with_restaurant(staff_jwt_client, restaurant):
    payload = {
        "email": "svc2@example.com",
        "password": "SvcPass123!",
        "is_service_account": True,
        "restaurant": restaurant.id,
    }
    response = staff_jwt_client.post(REGISTER_URL, payload, format="json")
    assert response.status_code == 201, response.content
    data = response.json()
    assert data["email"] == payload["email"]
    user = User.objects.get(email=payload["email"])
    assert user.is_service_account is True
    assert user.restaurant_id == restaurant.id


@pytest.mark.django_db
def test_me_endpoint_get(auth_jwt_client, user):
    response = auth_jwt_client.get(ME_URL)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == user.email


@pytest.mark.django_db
def test_me_update_password_and_names(auth_jwt_client, user):
    payload = {
        "first_name": "NewFirst",
        "last_name": "NewLast",
        "current_password": "password123",
        "new_password": "NewStrongPass123!",
    }
    response = auth_jwt_client.patch(ME_URL, payload, format="json")
    assert response.status_code in (200, 204), response.content
    user.refresh_from_db()
    assert user.first_name == "NewFirst"
    assert user.last_name == "NewLast"
    assert user.check_password("NewStrongPass123!")


@pytest.mark.django_db
def test_token_obtain(api_client, user):
    payload = {"email": user.email, "password": "password123"}
    response = api_client.post(TOKEN_URL, payload, format="json")
    assert response.status_code == 200
    body = response.json()
    assert "access" in body and "refresh" in body
