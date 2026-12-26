from django.urls import path
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views_lab07 import InternshipRequestViewSet, StudentProfileViewSet
from .views import (
    InternshipRequestDetailView,
    InternshipRequestListCreateView,
)

router = DefaultRouter()
router.register("students", StudentProfileViewSet, basename="student")
router.register("requests", InternshipRequestViewSet, basename="internship-request")

urlpatterns = [
    path(
        "api/v1/internships/",
        InternshipRequestListCreateView.as_view(),
        name="internship-list-create",
    ),
    path(
        "api/v1/internships/<int:pk>/",
        InternshipRequestDetailView.as_view(),
        name="internship-detail",
    ),
    path("api/v1/", include(router.urls)),
]