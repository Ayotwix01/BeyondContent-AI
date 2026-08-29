from django.db import models
from django.core import signing
from django.conf import settings

class SocialAccount(models.Model):
    class Platform(models.TextChoices):
        LINKEDIN = "linkedin", "LinkedIn"; TWITTER = "twitter", "X / Twitter"; YOUTUBE = "youtube", "YouTube"; TIKTOK = "tiktok", "TikTok"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="social_accounts")
    platform = models.CharField(max_length=20, choices=Platform.choices)
    platform_user_id = models.CharField(max_length=255)
    platform_username = models.CharField(max_length=255, blank=True)
    access_token = models.TextField()
    refresh_token = models.TextField(blank=True)
    token_expires_at = models.DateTimeField(null=True, blank=True)
    scopes = models.JSONField(default=list, blank=True)
    connected_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    class Meta: constraints = [models.UniqueConstraint(fields=("user", "platform", "platform_user_id"), name="unique_social_account")]
    def set_tokens(self, access, refresh=""):
        self.access_token = signing.dumps(access, salt="beyondcontent-access")
        self.refresh_token = signing.dumps(refresh, salt="beyondcontent-refresh") if refresh else ""
    def get_access_token(self): return signing.loads(self.access_token, salt="beyondcontent-access")
    def get_refresh_token(self): return signing.loads(self.refresh_token, salt="beyondcontent-refresh") if self.refresh_token else ""

class CreatorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="creator_profile")
    creator_name = models.CharField(max_length=120)
    bio = models.TextField(blank=True)
    expertise = models.JSONField(default=list, blank=True)
    topics = models.JSONField(default=list, blank=True)
    target_audience = models.CharField(max_length=240, blank=True)
    preferred_tone = models.CharField(max_length=120, default="authentic and clear")
    writing_style = models.CharField(max_length=240, blank=True)
    avoid = models.TextField(blank=True)
    handles = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

class Activity(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activities")
    title = models.CharField(max_length=160)
    learned = models.TextField(blank=True)
    built = models.TextField(blank=True)
    problems_solved = models.TextField(blank=True)
    events_attended = models.TextField(blank=True)
    discoveries = models.TextField(blank=True)
    project_updates = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ContentItem(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT"; GENERATED = "GENERATED"; REVIEW = "REVIEW"; APPROVED = "APPROVED"; REJECTED = "REJECTED"; SCHEDULED = "SCHEDULED"; PUBLISHED = "PUBLISHED"
    class Platform(models.TextChoices):
        LINKEDIN = "linkedin"; TWITTER = "twitter"; YOUTUBE = "youtube"; TIKTOK = "tiktok"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="content_items")
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name="content_items")
    platform = models.CharField(max_length=20, choices=Platform.choices)
    body = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: indexes = [models.Index(fields=("user", "status"), name="content_user_status_idx")]

class Schedule(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"; PROCESSING = "PROCESSING"; PUBLISHED = "PUBLISHED"; FAILED = "FAILED"; CANCELLED = "CANCELLED"
    content = models.ForeignKey(ContentItem, on_delete=models.CASCADE, related_name="schedules")
    platform = models.CharField(max_length=20, choices=ContentItem.Platform.choices)
    social_account = models.ForeignKey(SocialAccount, on_delete=models.PROTECT, related_name="schedules")
    scheduled_for = models.DateTimeField()
    timezone = models.CharField(max_length=64, default="UTC")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    published_at = models.DateTimeField(null=True, blank=True)
    external_post_id = models.CharField(max_length=255, blank=True)
    failure_reason = models.TextField(blank=True)
    retry_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: indexes = [models.Index(fields=("status", "scheduled_for"), name="schedule_status_time_idx")]

class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=40)
    message = models.CharField(max_length=255)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: indexes = [models.Index(fields=("user", "read_at"), name="notification_unread_idx")]

class AnalyticsSnapshot(models.Model):
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name="analytics")
    platform = models.CharField(max_length=20)
    external_post_id = models.CharField(max_length=255)
    published_at = models.DateTimeField(null=True, blank=True)
    metrics = models.JSONField(default=dict)
    observed_at = models.DateTimeField(auto_now_add=True)

class GitHubContentIdea(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="github_ideas")
    repository = models.CharField(max_length=255)
    activity_type = models.CharField(max_length=40)
    activity_reference = models.CharField(max_length=255)
    summary = models.TextField()
    suggested_topic = models.CharField(max_length=255, blank=True)
    importance_score = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    processed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
