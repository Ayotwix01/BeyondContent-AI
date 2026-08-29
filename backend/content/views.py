import os
from django.core import signing
from django.http import HttpResponseRedirect
from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import Activity, AnalyticsSnapshot, ContentItem, CreatorProfile, GitHubContentIdea, Notification, Schedule, SocialAccount
from .permissions import IsOwner
from .serializers import ActivitySerializer, AnalyticsSerializer, ContentSerializer, GitHubIdeaSerializer, NotificationSerializer, ProfileSerializer, RegisterSerializer, ScheduleSerializer, SocialAccountSerializer
from rest_framework.authtoken.models import Token
from ai.service import ContentGenerationService
from publishing.registry import get_provider
from .tasks import publish_schedule

OAUTH_VARIABLES = {
    "linkedin": ("LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET", "LINKEDIN_REDIRECT_URI"),
    "twitter": ("X_CLIENT_ID", "X_CLIENT_SECRET", "X_REDIRECT_URI"),
    "youtube": ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REDIRECT_URI"),
    "tiktok": ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REDIRECT_URI"),
}

class ProfileViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    def retrieve(self, request, pk=None):
        profile, _ = CreatorProfile.objects.get_or_create(user=request.user, defaults={"creator_name": request.user.get_username()})
        return Response(ProfileSerializer(profile).data)
    def update(self, request, pk=None):
        profile, _ = CreatorProfile.objects.get_or_create(user=request.user, defaults={"creator_name": request.user.get_username()})
        serializer = ProfileSerializer(profile, data=request.data, partial=True); serializer.is_valid(raise_exception=True); serializer.save(); return Response(serializer.data)

class OwnedViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsOwner]
    def perform_create(self, serializer): serializer.save(user=self.request.user)

class ActivityViewSet(OwnedViewSet):
    serializer_class = ActivitySerializer
    def get_queryset(self): return Activity.objects.filter(user=self.request.user).order_by("-created_at")

class ContentViewSet(OwnedViewSet):
    serializer_class = ContentSerializer
    def get_queryset(self): return ContentItem.objects.filter(user=self.request.user).select_related("activity").order_by("-updated_at")
    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None): return self._transition(request, self.get_object(), ContentItem.Status.APPROVED)
    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None): return self._transition(request, self.get_object(), ContentItem.Status.REJECTED)
    @action(detail=True, methods=["post"])
    def regenerate(self, request, pk=None):
        item = self.get_object()
        profile, _ = CreatorProfile.objects.get_or_create(user=request.user, defaults={"creator_name": request.user.get_username()})
        try: item.body = ContentGenerationService().generate_platform(profile, item.activity, item.platform)
        except ValueError as exc: return Response({"detail": str(exc)}, status=422)
        item.status = ContentItem.Status.GENERATED; item.feedback = ""; item.save()
        return Response(self.get_serializer(item).data)
    def _transition(self, request, item, state):
        if item.status not in [ContentItem.Status.GENERATED, ContentItem.Status.REVIEW, ContentItem.Status.REJECTED]: return Response({"detail":"This content is not ready for review."}, status=400)
        item.status = state; item.feedback = request.data.get("feedback", item.feedback); item.save(); return Response(self.get_serializer(item).data)

class SocialAccountViewSet(OwnedViewSet):
    serializer_class = SocialAccountSerializer
    def get_queryset(self): return SocialAccount.objects.filter(user=self.request.user).order_by("platform")
    @action(detail=False, methods=["get"], url_path=r"connect/(?P<platform>linkedin|twitter|youtube|tiktok)")
    def connect(self, request, platform=None):
        missing = [name for name in OAUTH_VARIABLES[platform] if not os.getenv(name)]
        if missing: return Response({"detail": f"{platform.title()} connection is not configured yet.", "missing_variables": missing}, status=503)
        state = signing.dumps({"user_id": request.user.id, "platform": platform}, salt="beyondcontent-oauth")
        return Response({"authorization_url": get_provider(platform).authorization_url(state)})

@api_view(["GET"])
@permission_classes([AllowAny])
def linkedin_callback(request):
    try: state = signing.loads(request.query_params.get("state", ""), salt="beyondcontent-oauth", max_age=600)
    except signing.BadSignature: return Response({"detail": "The LinkedIn authorization state is invalid or expired."}, status=400)
    if state.get("platform") != "linkedin" or not request.query_params.get("code"): return Response({"detail": "LinkedIn authorization was incomplete."}, status=400)
    try:
        provider = get_provider("linkedin"); token_data = provider.exchange_code(request.query_params["code"], request.query_params.get("state")); info = provider.account_info(token_data["access_token"])
    except Exception as exc: return Response({"detail": str(exc)}, status=502)
    account, _ = SocialAccount.objects.update_or_create(user_id=state["user_id"], platform="linkedin", platform_user_id=str(info["id"]), defaults={"platform_username": info.get("username", ""), "is_active": True, "scopes": ["openid", "profile", "email", "w_member_social"]})
    account.set_tokens(token_data["access_token"], token_data.get("refresh_token", "")); account.save(update_fields=["access_token", "refresh_token", "platform_username", "scopes", "is_active", "updated_at"])
    return HttpResponseRedirect(f"{os.getenv('FRONTEND_URL', 'http://localhost:5173')}?connected=linkedin")

@api_view(["GET"])
@permission_classes([AllowAny])
def social_callback(request, platform):
    try: state = signing.loads(request.query_params.get("state", ""), salt="beyondcontent-oauth", max_age=600)
    except signing.BadSignature: return Response({"detail": "The authorization state is invalid or expired."}, status=400)
    if state.get("platform") != platform or not request.query_params.get("code"): return Response({"detail": f"{platform.title()} authorization was incomplete."}, status=400)
    try:
        provider = get_provider(platform); token_data = provider.exchange_code(request.query_params["code"], request.query_params.get("state")); info = provider.account_info(token_data["access_token"])
    except Exception as exc: return Response({"detail": str(exc)}, status=502)
    account, _ = SocialAccount.objects.update_or_create(user_id=state["user_id"], platform=platform, platform_user_id=str(info["id"]), defaults={"platform_username": info.get("username", ""), "is_active": True, "scopes": token_data.get("scope", "").split() if isinstance(token_data.get("scope"), str) else []})
    account.set_tokens(token_data["access_token"], token_data.get("refresh_token", "")); account.save(update_fields=["access_token", "refresh_token", "platform_username", "scopes", "is_active", "updated_at"])
    return HttpResponseRedirect(f"{os.getenv('FRONTEND_URL', 'http://localhost:5173')}?connected={platform}")

class ScheduleViewSet(OwnedViewSet):
    serializer_class = ScheduleSerializer
    def get_queryset(self): return Schedule.objects.filter(content__user=self.request.user).select_related("content", "social_account").order_by("scheduled_for")
    def perform_create(self, serializer):
        schedule = serializer.save()
        publish_schedule.apply_async(args=[schedule.id], eta=schedule.scheduled_for)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        schedule = self.get_object()
        if schedule.status in [Schedule.Status.PUBLISHED, Schedule.Status.CANCELLED]: return Response({"detail":"This schedule cannot be cancelled."}, status=400)
        schedule.status = Schedule.Status.CANCELLED; schedule.save(); return Response(self.get_serializer(schedule).data)
    @action(detail=True, methods=["post"])
    def retry(self, request, pk=None):
        schedule = self.get_object()
        if schedule.status != Schedule.Status.FAILED: return Response({"detail":"Only failed schedules can be retried."}, status=400)
        schedule.status = Schedule.Status.PENDING; schedule.failure_reason = ""; schedule.save(); return Response(self.get_serializer(schedule).data)

class NotificationViewSet(OwnedViewSet):
    serializer_class = NotificationSerializer
    def get_queryset(self): return Notification.objects.filter(user=self.request.user).order_by("-created_at")
    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        item=self.get_object(); item.read_at=__import__("django.utils.timezone", fromlist=["now"]).now(); item.save(update_fields=["read_at"]); return Response(self.get_serializer(item).data)
    @action(detail=False, methods=["post"])
    def read_all(self, request):
        Notification.objects.filter(user=request.user, read_at__isnull=True).update(read_at=__import__("django.utils.timezone", fromlist=["now"]).now())
        return Response({"updated": True})

class AnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AnalyticsSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self): return AnalyticsSnapshot.objects.filter(schedule__content__user=self.request.user).order_by("-observed_at")

class GitHubIdeaViewSet(OwnedViewSet):
    serializer_class = GitHubIdeaSerializer
    def get_queryset(self): return GitHubContentIdea.objects.filter(user=self.request.user).order_by("-created_at")

@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data); serializer.is_valid(raise_exception=True); user = serializer.save(); token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "username": user.username}, status=201)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def generate(request):
    activity = Activity.objects.filter(user=request.user, pk=request.data.get("activity_id")).first()
    if not activity: return Response({"detail":"A valid activity_id is required."}, status=status.HTTP_400_BAD_REQUEST)
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user, defaults={"creator_name": request.user.get_username()})
    try:
        with transaction.atomic():
            results = ContentGenerationService().generate(profile, activity)
            items = [ContentItem.objects.create(user=request.user, activity=activity, platform=platform, body=body, status=ContentItem.Status.GENERATED) for platform, body in results.items()]
    except ValueError as exc: return Response({"detail": str(exc)}, status=422)
    return Response(ContentSerializer(items, many=True).data, status=201)
