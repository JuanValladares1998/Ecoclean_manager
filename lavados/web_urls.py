from django.urls import path
from .web_views import (
    DashboardView, WashListView, WashCreateView, WashUpdateView,
    NotificationListView, NotificationMarkReadView, ExportExcelView
)

urlpatterns = [
    path('', DashboardView.as_view(), name="dashboard"),
    path('lavados/', WashListView.as_view(), name="lavado_list"),
    path('lavados/nuevo/', WashCreateView.as_view(), name="lavado_create"),
    path('lavados/<int:pk>/editar/', WashUpdateView.as_view(), name="lavado_update"),
    path('notificaciones/', NotificationListView.as_view(), name="notifications"),
    path('notificaciones/<int:pk>/leer/', NotificationMarkReadView.as_view(), name="notif_mark_read"),
    path('exportar/', ExportExcelView.as_view(), name="export_excel"),
]
