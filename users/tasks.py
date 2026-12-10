from datetime import timedelta

from celery import shared_task
from django.db.models import Q
from django.utils import timezone

from users.models import User

# === ПЕРИОДИЧЕСКАЯ ЗАДАЧА БЛОКИРОВКИ НЕАКТИВНЫХ ПОЛЬЗОВАТЕЛЕЙ ===
@shared_task
def deactivate_inactive_users() -> int:
    """Блокирует (is_active=False) пользователей, не заходивших на платформу более 30 дней."""
    threshold = timezone.now() - timedelta(days=30)

    inactive_users = User.objects.filter(
        is_active=True,
        is_staff=False,
        is_superuser=False,
    ).filter(
        Q(last_login__lt=threshold) | Q(last_login__isnull=True, date_joined__lt=threshold)
    )

    # обновляем всех найденных пользователей одним батч-запросом в БД
    return inactive_users.update(is_active=False)
