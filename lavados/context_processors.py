# lavados/context_processors.py
from .models import Notification
def global_notification_counts(request):
    if not request.user.is_authenticated:
        return {}
    if request.user.is_superuser or request.user.groups.filter(name="supervisor").exists():
        unread = Notification.objects.filter(read_at__isnull=True).count()
        return {"notif_unread_count": unread}
    return {}
