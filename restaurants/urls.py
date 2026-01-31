from django.urls import path, include
from rest_framework.routers import DefaultRouter
from restaurants.views import RestaurantViewSet

app_name = "restaurants"

router = DefaultRouter()
router.register("restaurants", RestaurantViewSet)


urlpatterns = [
    path("", include(router.urls)),
]
