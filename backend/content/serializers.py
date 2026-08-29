from rest_framework import serializers
from .models import Activity, AnalyticsSnapshot, ContentItem, CreatorProfile, GitHubContentIdea, Notification, Schedule, SocialAccount

class ProfileSerializer(serializers.ModelSerializer):
    class Meta: model = CreatorProfile; exclude = ("user",)

class ActivitySerializer(serializers.ModelSerializer):
    class Meta: model = Activity; exclude = ("user",)

class ContentSerializer(serializers.ModelSerializer):
    class Meta: model = ContentItem; read_only_fields = ("user", "created_at", "updated_at"); fields = "__all__"
    def validate_activity(self, value):
        request = self.context.get("request")
        if request and value.user_id != request.user.id:
            raise serializers.ValidationError("You can only use your own activities.")
        return value

class SocialAccountSerializer(serializers.ModelSerializer):
    class Meta: model = SocialAccount; exclude = ("user", "access_token", "refresh_token")

class ScheduleSerializer(serializers.ModelSerializer):
    class Meta: model = Schedule; read_only_fields = ("status", "published_at", "external_post_id", "failure_reason", "retry_count", "created_at", "updated_at"); fields = "__all__"
    def validate(self, attrs):
        request = self.context["request"]
        content = attrs.get("content", getattr(self.instance, "content", None)); account = attrs.get("social_account", getattr(self.instance, "social_account", None))
        if content.user_id != request.user.id or account.user_id != request.user.id: raise serializers.ValidationError("You can only schedule your own content and account.")
        if content.status != ContentItem.Status.APPROVED: raise serializers.ValidationError("Only approved content can be scheduled.")
        if account.platform != attrs.get("platform", getattr(self.instance, "platform", None)): raise serializers.ValidationError("The account platform must match the content platform.")
        if not attrs.get("scheduled_for", getattr(self.instance, "scheduled_for", None)).tzinfo: raise serializers.ValidationError("scheduled_for must be timezone-aware.")
        return attrs

class NotificationSerializer(serializers.ModelSerializer):
    class Meta: model = Notification; exclude = ("user",)

class AnalyticsSerializer(serializers.ModelSerializer):
    class Meta: model = AnalyticsSnapshot; exclude = ("schedule",)

class GitHubIdeaSerializer(serializers.ModelSerializer):
    class Meta: model = GitHubContentIdea; exclude = ("user",)
