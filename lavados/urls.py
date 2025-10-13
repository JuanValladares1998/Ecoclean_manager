from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WashRecordViewSet, NotificationViewSet, MyProfileViewSet

router = DefaultRouter()
router.register(r'lavados', WashRecordViewSet, basename='lavados')
router.register(r'notificaciones', NotificationViewSet, basename='notificaciones')
router.register(r'mi-perfil', MyProfileViewSet, basename='mi-perfil')

urlpatterns = [
    path('', include(router.urls)),
]
