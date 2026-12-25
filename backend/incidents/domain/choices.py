from django.db.models import TextChoices


class Priority(TextChoices):
    S1 = "S1"
    S2 = "S2"
    S3 = "S3"


class Status(TextChoices):
    OPEN = "open", "Открыт"
    IN_PROGRESS = "in_progress", "В работе"
    RESOLVED = "resolved", "Решён"
