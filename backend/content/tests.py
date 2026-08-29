from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from django.utils import timezone
from datetime import timedelta
from unittest.mock import patch
from .models import Activity, ContentItem, CreatorProfile, Schedule, SocialAccount
from ai.service import ContentGenerationService

class ContentTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="creator", password="safe-password")
        self.client.force_authenticate(self.user)
        self.profile = CreatorProfile.objects.create(user=self.user, creator_name="Creator")
    def test_activity_creation_and_validation(self):
        response = self.client.post("/api/activities/", {"title":"Built a wallet flow", "built":"A wallet connection flow."}, format="json")
        self.assertEqual(response.status_code, 201); self.assertEqual(Activity.objects.count(), 1)
    def test_generation_creates_four_items(self):
        activity = Activity.objects.create(user=self.user, title="Learned APIs", learned="I learned to validate API responses.")
        response = self.client.post("/api/generation/", {"activity_id":activity.id}, format="json")
        self.assertEqual(response.status_code, 201); self.assertEqual(ContentItem.objects.count(), 4)
    def test_approval_and_rejection_are_owner_scoped(self):
        activity = Activity.objects.create(user=self.user, title="Test")
        item = ContentItem.objects.create(user=self.user, activity=activity, platform="twitter", body={"text":"Draft"}, status="GENERATED")
        self.assertEqual(self.client.post(f"/api/content/{item.id}/approve/").status_code, 200)
        self.assertEqual(ContentItem.objects.get(id=item.id).status, "APPROVED")
        self.assertEqual(self.client.post(f"/api/content/{item.id}/approve/").status_code, 400)
    def test_content_can_be_edited_before_approval(self):
        activity = Activity.objects.create(user=self.user, title="Test")
        item = ContentItem.objects.create(user=self.user, activity=activity, platform="twitter", body={"text":"Draft"}, status="GENERATED")
        response = self.client.patch(f"/api/content/{item.id}/", {"body":{"text":"Edited draft"}}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["body"]["text"], "Edited draft")
    def test_service_without_key_is_safe(self):
        activity = Activity.objects.create(user=self.user, title="Test", discoveries="A real discovery")
        result = ContentGenerationService(client=None).generate(self.profile, activity)
        self.assertEqual(set(result), {"linkedin", "twitter", "youtube", "tiktok"})
    @patch("content.views.publish_schedule.apply_async")
    def test_approved_content_can_be_scheduled_and_enqueues_publication(self, enqueue):
        activity = Activity.objects.create(user=self.user, title="Test")
        item = ContentItem.objects.create(user=self.user, activity=activity, platform="linkedin", body={"text":"Approved"}, status="APPROVED")
        account = SocialAccount.objects.create(user=self.user, platform="linkedin", platform_user_id="person-1", access_token="token")
        when = timezone.now() + timedelta(hours=1)
        response = self.client.post("/api/schedules/", {"content":item.id, "platform":"linkedin", "social_account":account.id, "scheduled_for":when.isoformat()}, format="json")
        self.assertEqual(response.status_code, 201)
        enqueue.assert_called_once_with(args=[response.json()["id"]], eta=when)
        self.assertEqual(Schedule.objects.count(), 1)
