from django.conf import settings
from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenRefreshView

from my_project.admindashboard.api.views import AdminDashboardView
from my_project.contentapp.api.views import AdminContentReviewViewSet
from my_project.contentapp.api.views import AgeGroupViewSet
from my_project.contentapp.api.views import CategoryViewSet
from my_project.contentapp.api.views import ContentViewSet
from my_project.notificationcenter.api.views import DeviceTokenViewSet
from my_project.notificationcenter.api.views import NotificationViewSet
from my_project.reporting.api.views import AdminReportViewSet
from my_project.reporting.api.views import ReportViewSet
from my_project.users.api.jwt import ActiveUserTokenObtainPairView
from my_project.users.api.views import AdminSignupView
from my_project.users.api.views import AdminUserViewSet
from my_project.users.api.views import CreatorSignupView
from my_project.users.api.views import UserViewSet

router = DefaultRouter() if settings.DEBUG else SimpleRouter()

router.register("users", UserViewSet)
router.register("admin/users", AdminUserViewSet, basename="admin-users")
router.register("content", ContentViewSet, basename="content")
router.register("admin/content-review", AdminContentReviewViewSet, basename="content-review")
router.register("categories", CategoryViewSet, basename="categories")
router.register("age-groups", AgeGroupViewSet, basename="age-groups")
router.register("reports", ReportViewSet, basename="reports")
router.register("admin/reports", AdminReportViewSet, basename="admin-reports")
router.register("notifications", NotificationViewSet, basename="notifications")
router.register("devices", DeviceTokenViewSet, basename="devices")


app_name = "api"
urlpatterns = [
	*router.urls,
	path("auth/creator-signup/", CreatorSignupView.as_view(), name="creator-signup"),
	path("auth/admin-signup/", AdminSignupView.as_view(), name="admin-signup"),
	path("auth/token/", ActiveUserTokenObtainPairView.as_view(), name="token-obtain"),
	path("auth/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
	path("admin/dashboard/", AdminDashboardView.as_view(), name="admin-dashboard"),
]
