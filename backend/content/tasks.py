from celery import shared_task
from django.db import transaction
from django.utils import timezone
from publishing.base import ProviderError
from publishing.registry import get_provider
from .models import Schedule

@shared_task(bind=True, max_retries=3)
def publish_schedule(self, schedule_id):
    with transaction.atomic():
        schedule = Schedule.objects.select_for_update().select_related("content", "social_account").get(pk=schedule_id)
        if schedule.status in [Schedule.Status.PUBLISHED, Schedule.Status.CANCELLED]: return schedule.status
        if schedule.content.status != "APPROVED":
            schedule.status = Schedule.Status.FAILED; schedule.failure_reason = "Content is no longer approved."; schedule.save(update_fields=["status", "failure_reason", "updated_at"]); return schedule.status
        if not schedule.social_account.is_active:
            schedule.status = Schedule.Status.FAILED; schedule.failure_reason = "Social account is disconnected."; schedule.save(update_fields=["status", "failure_reason", "updated_at"]); return schedule.status
        schedule.status = Schedule.Status.PROCESSING; schedule.save(update_fields=["status", "updated_at"])
    try:
        provider = get_provider(schedule.platform)
        body = schedule.content.body
        normalized = {"text": body.get("text") or body.get("script") or body.get("caption", ""), "title": body.get("title", ""), "description": body.get("description", ""), "hashtags": body.get("hashtags", []), "author": f"urn:li:person:{schedule.social_account.platform_user_id}"}
        result = provider.publish(schedule.social_account.get_access_token(), normalized)
    except Exception as exc:
        Schedule.objects.filter(pk=schedule_id).update(status=Schedule.Status.FAILED, failure_reason=str(exc), retry_count=schedule.retry_count + 1)
        raise
    Schedule.objects.filter(pk=schedule_id, status=Schedule.Status.PROCESSING).update(status=Schedule.Status.PUBLISHED, external_post_id=result.external_id, published_at=timezone.now())
    return Schedule.Status.PUBLISHED

@shared_task
def retry_failed_publication(schedule_id):
    schedule = Schedule.objects.get(pk=schedule_id)
    if schedule.status != Schedule.Status.FAILED: return schedule.status
    schedule.status = Schedule.Status.PENDING; schedule.save(update_fields=["status", "updated_at"])
    return publish_schedule.delay(schedule_id).id
