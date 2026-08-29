from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("content", "0004_video_analytics_github")]
    operations = [migrations.AddIndex(model_name="schedule", index=models.Index(fields=["status", "scheduled_for"], name="schedule_status_time_idx")), migrations.AddIndex(model_name="contentitem", index=models.Index(fields=["user", "status"], name="content_user_status_idx")), migrations.AddIndex(model_name="notification", index=models.Index(fields=["user", "read_at"], name="notification_unread_idx"))]
