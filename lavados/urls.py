from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WashRecordViewSet, NotificationViewSet

router = DefaultRouter()
router.register(r'lavados', WashRecordViewSet, basename='lavados')
router.register(r'notificaciones', NotificationViewSet, basename='notificaciones')

urlpatterns = [
    path('', include(router.urls)),
]
