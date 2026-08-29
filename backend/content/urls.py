from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ActivityViewSet, AnalyticsViewSet, ContentViewSet, GitHubIdeaViewSet, NotificationViewSet, ProfileViewSet, ScheduleViewSet, SocialAccountViewSet, generate, linkedin_callback, register, social_callback

router = DefaultRouter()
router.register("activities", ActivityViewSet, basename="activity")
router.register("content", ContentViewSet, basename="content")
router.register("accounts", SocialAccountViewSet, basename="account")
router.register("schedules", ScheduleViewSet, basename="schedule")
router.register("notifications", NotificationViewSet, basename="notification")
router.register("analytics", AnalyticsViewSet, basename="analytics")
router.register("github/ideas", GitHubIdeaViewSet, basename="github-idea")
urlpatterns = [path("profile/", ProfileViewSet.as_view({"get":"retrieve", "patch":"update", "put":"update"}), {"pk":"me"}), path("generation/", generate), path("auth/register/", register), path("accounts/linkedin/callback/", linkedin_callback), path("accounts/<str:platform>/callback/", social_callback), path("", include(router.urls))]
