from django.urls import path
from .web_views import (
    DashboardView, WashListView, WashCreateView, WashUpdateView,
    NotificationListView, NotificationMarkReadView, ExportExcelView,
    MyProfileView, MyProfileUpdateView, UserCreateWithProfileView
)

urlpatterns = [
    path('', DashboardView.as_view(), name="dashboard"),
    path('lavados/', WashListView.as_view(), name="lavado_list"),
    path('lavados/nuevo/', WashCreateView.as_view(), name="lavado_create"),
    path('lavados/<int:pk>/editar/', WashUpdateView.as_view(), name="lavado_update"),
    path('notificaciones/', NotificationListView.as_view(), name="notifications"),
    path('notificaciones/<int:pk>/leer/', NotificationMarkReadView.as_view(), name="notif_mark_read"),
    path('exportar/', ExportExcelView.as_view(), name="export_excel"),
    path("perfil/", MyProfileView.as_view(), name="my_profile"),
    path("perfil/editar/", MyProfileUpdateView.as_view(), name="my_profile_edit"),
    path("usuarios/nuevo/", UserCreateWithProfileView.as_view(), name="user_create"),
]
